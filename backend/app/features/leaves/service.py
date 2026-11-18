"""Nghiệp vụ nghỉ phép: tạo đơn, xem trước số ngày, liệt kê theo phạm vi, duyệt/từ chối, hủy (docs/spec.md §3.6, §8).

Quyết định MVP: duyệt một bước, do quản lý trực tiếp hoặc HR/ADMIN; không ai tự duyệt đơn của chính mình.
Chỉ đơn ĐÃ DUYỆT mới làm nhân viên được miễn check-in (xem `checkins/status_resolver.py`).
Các chính sách chặt chẽ (xin bù ngày đã qua, ngày làm việc, hủy đơn đã duyệt) nằm ở `policy.py`.
"""

from datetime import date
from typing import Any

from bson import ObjectId

from app.core.business_time import to_business_date
from app.core.config import Settings
from app.core.errors import conflict, forbidden_role, forbidden_scope, not_found, validation_error
from app.core.principal import AuthUser
from app.core.roles import HR_ROLES
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.employees.scope import visible_employee_ids
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.mappers import to_leave_out
from app.features.leaves.permissions import can_cancel_leave, can_decide_leave, can_view_leave
from app.features.leaves.policy import (
    WorkingDays,
    cancel_requires_note,
    check_start_date,
    owner_may_cancel,
    working_days_in_range,
)
from app.features.leaves.queries import build_leave_query
from app.features.leaves.repository import LeaveRepository
from app.features.leaves.rules import LeaveRange, ranges_conflict
from app.features.leaves.schemas import (
    DayPart,
    LeaveCreate,
    LeaveListQuery,
    LeaveOut,
    LeavePreviewOut,
    LeavePreviewQuery,
    LeaveStatus,
    SkippedDay,
)
from app.features.schedules.effective import ScheduleResolver
from app.shared.object_id import parse_object_id, to_object_id, to_str_id
from app.shared.pagination import Page, PageParams

_CONFLICT_MESSAGE = "Đã có đơn nghỉ trùng thời gian với đơn này."


class LeaveService:
    """Nghiệp vụ nghỉ phép; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        leaves: LeaveRepository,
        employees: EmployeeRepository,
        holidays: HolidayRepository,
        schedules: ScheduleResolver,
        audit: AuditLogger,
        settings: Settings,
    ) -> None:
        self._leaves = leaves
        self._employees = employees
        self._holidays = holidays
        self._schedules = schedules
        self._audit = audit
        self._settings = settings

    async def create_leave(self, actor: AuthUser, data: LeaveCreate) -> LeaveOut:
        """Tạo đơn nghỉ ở trạng thái chờ duyệt, sau khi qua các kiểm tra chính sách.

        Kiểm tra theo thứ tự: quyền tạo hộ → ngày bắt đầu (xin bù) → có ngày làm việc → trùng đơn khác.
        """
        owner_id = to_object_id(data.employee_id) or ObjectId(actor.id)
        if str(owner_id) != actor.id and actor.role not in HR_ROLES:
            raise forbidden_role("Chỉ Nhân sự hoặc Quản trị viên được tạo đơn nghỉ hộ người khác.")
        owner = await self._employees.get_by_id(owner_id)
        if owner is None or owner["status"] != EmploymentStatus.ACTIVE.value:
            raise validation_error("Nhân viên không tồn tại hoặc đã nghỉ việc.", {"field": "employee_id"})

        today = self._today()
        can_backdate = actor.role in HR_ROLES
        problem = check_start_date(
            leave_type=data.type,
            from_date=data.from_date,
            today=today,
            sick_backdate_days=self._settings.leave_sick_backdate_days,
            can_backdate=can_backdate,
        )
        if problem is not None:
            raise validation_error(problem, {"field": "from_date", "rule": "LEAVE_START_DATE"})

        working = await self._working_days(owner, data.from_date, data.to_date)
        if working.count == 0:
            raise validation_error(
                "Khoảng ngày này không có ngày làm việc nào (toàn ngày nghỉ hằng tuần hoặc ngày lễ).",
                {"field": "from_date", "rule": "LEAVE_NO_WORKING_DAYS"},
            )

        new_range = LeaveRange(data.from_date.isoformat(), data.to_date.isoformat(), data.day_part)
        await self._ensure_no_conflict(owner_id, new_range)

        now = utcnow()
        document = {
            "employee_id": owner_id,
            "from_date": new_range.from_date,
            "to_date": new_range.to_date,
            "day_part": data.day_part.value,
            "type": data.type.value,
            "reason": data.reason,
            "status": LeaveStatus.PENDING.value,
            "decided_by": None,
            "decided_at": None,
            "decision_note": None,
            "created_by": ObjectId(actor.id),
            "created_at": now,
            "updated_at": now,
        }
        created = await self._leaves.insert(document)
        await self._withdraw_if_lost_race(created, owner_id, new_range)

        changes: dict[str, Any] = {
            "employee_id": {"to": str(owner_id)},
            "from_date": {"to": created["from_date"]},
            "to_date": {"to": created["to_date"]},
            "day_part": {"to": created["day_part"]},
        }
        if can_backdate and data.from_date < today:
            changes["backdated"] = {"to": True}  # HR/ADMIN tạo cho ngày đã qua: ghi rõ để truy vết
        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.LEAVE_CREATE,
            resource="leave",
            resource_id=str(created["_id"]),
            changes=changes,
        )
        return to_leave_out(created, {owner_id: owner["full_name"]}, today.isoformat())

    async def preview(self, actor: AuthUser, query: LeavePreviewQuery) -> LeavePreviewOut:
        """Số ngày làm việc thực sự bị trừ của một khoảng nghỉ (theo lịch của chính người gọi và ngày lễ công ty)."""
        me = await self._employees.get_by_id(ObjectId(actor.id))
        if me is None:
            raise not_found("Nhân viên")
        working = await self._working_days(me, query.from_date, query.to_date)
        factor = 1.0 if query.day_part == DayPart.FULL else 0.5
        return LeavePreviewOut(
            working_days=working.count * factor,
            skipped=[SkippedDay(date=iso, reason=reason) for iso, reason in working.skipped],
        )

    async def list_leaves(self, actor: AuthUser, filters: LeaveListQuery, params: PageParams) -> Page[LeaveOut]:
        """Danh sách theo phạm vi: HR/ADMIN tất cả, MANAGER mình và nhóm trực tiếp, EMPLOYEE chỉ của mình."""
        visible = await visible_employee_ids(actor, self._employees)
        query = build_leave_query(
            visible_employee_ids=visible,
            employee_id=to_object_id(filters.employee_id),
            status=filters.status.value if filters.status else None,
            from_date=filters.from_date,
            to_date=filters.to_date,
        )
        if query is None:
            return Page.build([], params, 0)

        docs, total = await self._leaves.search(query, params.skip, params.limit)
        names = await self._names_of(self._people_in(docs))
        today_iso = self._today().isoformat()
        return Page.build([to_leave_out(doc, names, today_iso) for doc in docs], params, total)

    async def approve(self, actor: AuthUser, leave_id: str, note: str | None) -> LeaveOut:
        return await self._decide(actor, leave_id, LeaveStatus.APPROVED, note)

    async def reject(self, actor: AuthUser, leave_id: str, note: str | None) -> LeaveOut:
        """Từ chối bắt buộc có lý do để nhân viên biết vì sao và xin lại cho đúng."""
        if not (note or "").strip():
            raise validation_error("Cần ghi lý do khi từ chối đơn.", {"field": "note", "rule": "LEAVE_REJECT_NOTE"})
        return await self._decide(actor, leave_id, LeaveStatus.REJECTED, note)

    async def cancel(self, actor: AuthUser, leave_id: str, note: str | None) -> LeaveOut:
        """Hủy đơn đang chờ hoặc đã duyệt.

        Chủ đơn: đơn chờ duyệt hủy được bất cứ lúc nào; đơn đã duyệt chỉ hủy trước ngày bắt đầu nghỉ.
        HR/ADMIN: hủy được cả khi đã bắt đầu nghỉ nhưng phải ghi lý do.
        """
        leave, owner = await self._load_visible(actor, leave_id)
        if not can_cancel_leave(actor.role, actor.id, str(leave["employee_id"])):
            raise forbidden_scope("Bạn không thể hủy đơn này.")
        if leave["status"] not in (LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value):
            raise conflict("LEAVE_NOT_CANCELLABLE", "Chỉ hủy được đơn đang chờ duyệt hoặc đã duyệt.")

        today_iso = self._today().isoformat()
        is_hr = actor.role in HR_ROLES
        if not is_hr and not owner_may_cancel(leave["status"], leave["from_date"], today_iso):
            raise forbidden_scope("Đơn đã duyệt chỉ tự hủy được trước ngày bắt đầu nghỉ. Vui lòng liên hệ Nhân sự.")
        clean_note = (note or "").strip() or None
        if is_hr and cancel_requires_note(leave["status"], leave["from_date"], today_iso) and clean_note is None:
            raise validation_error(
                "Cần ghi lý do khi hủy đơn nghỉ đã bắt đầu.", {"field": "note", "rule": "LEAVE_CANCEL_NOTE"}
            )

        updated = await self._apply(
            leave,
            {
                "status": LeaveStatus.CANCELLED.value,
                "cancelled_by": ObjectId(actor.id),
                "cancelled_at": utcnow(),
                "cancel_note": clean_note,
            },
        )
        await self._record(actor, audit_actions.LEAVE_CANCEL, leave, leave["status"], LeaveStatus.CANCELLED.value)
        return await self._to_out(updated, owner)

    # --- Hàm phụ ---

    def _today(self) -> date:
        """Ngày nghiệp vụ hôm nay theo múi giờ công ty."""
        return to_business_date(utcnow(), self._settings.app_timezone)

    async def _working_days(self, owner: dict[str, Any], from_date: date, to_date: date) -> WorkingDays:
        """Đếm ngày làm việc của một nhân viên: theo lịch hiệu lực của họ và ngày lễ công ty trong khoảng."""
        schedule = (await self._schedules.for_employees([owner]))[owner["_id"]]
        holidays = await self._holidays.dates_between(from_date.isoformat(), to_date.isoformat())
        return working_days_in_range(from_date, to_date, schedule.weekdays, holidays)

    async def _ensure_no_conflict(self, owner_id: ObjectId, new_range: LeaveRange) -> None:
        """Từ chối nếu trùng thời gian với đơn đang chờ/đã duyệt của cùng người."""
        for existing in await self._leaves.find_active_overlapping(owner_id, new_range.from_date, new_range.to_date):
            if ranges_conflict(new_range, self._range_of(existing)):
                raise conflict("LEAVE_CONFLICT", _CONFLICT_MESSAGE)

    async def _withdraw_if_lost_race(self, created: dict[str, Any], owner_id: ObjectId, new_range: LeaveRange) -> None:
        """Chống hai đơn xung đột được gửi gần như cùng lúc (bấm gửi hai lần, hai thiết bị).

        Kiểm tra trước khi chèn không đủ vì cả hai request cùng thấy "chưa có đơn nào". Nên kiểm tra lại SAU khi chèn:
        nếu còn đơn khác xung đột có `_id` nhỏ hơn thì đơn này thua, tự rút lại và báo trùng. Khi hai đơn cùng thấy nhau
        (trường hợp bấm đúp), quy tắc "`_id` nhỏ thắng" là tất định nên đúng một đơn còn lại. Không dùng khóa phân tán;
        chỉ còn một cửa sổ cực hẹp (đơn có `_id` nhỏ hơn được ghi muộn hơn đơn kia) khiến cả hai cùng tồn tại, khi đó
        người duyệt vẫn thấy hai đơn trùng và từ chối một đơn.
        """
        for other in await self._leaves.find_active_overlapping(owner_id, new_range.from_date, new_range.to_date):
            if other["_id"] == created["_id"] or other["_id"] > created["_id"]:
                continue
            if ranges_conflict(new_range, self._range_of(other)):
                await self._leaves.delete(created["_id"])
                raise conflict("LEAVE_CONFLICT", _CONFLICT_MESSAGE)

    @staticmethod
    def _range_of(doc: dict[str, Any]) -> LeaveRange:
        return LeaveRange(doc["from_date"], doc["to_date"], DayPart(doc["day_part"]))

    async def _decide(self, actor: AuthUser, leave_id: str, outcome: LeaveStatus, note: str | None) -> LeaveOut:
        """Duyệt hoặc từ chối một đơn đang chờ. Đơn ngoài tầm nhìn trả 404; thấy nhưng không có quyền duyệt trả 403."""
        leave, owner = await self._load_visible(actor, leave_id)
        owner_manager_id = to_str_id(owner.get("manager_id")) if owner else None
        if not can_decide_leave(actor.role, actor.id, str(leave["employee_id"]), owner_manager_id):
            raise forbidden_scope("Bạn không có quyền duyệt đơn này (không thể tự duyệt đơn của chính mình).")
        if leave["status"] != LeaveStatus.PENDING.value:
            raise conflict("LEAVE_NOT_PENDING", "Đơn này đã được xử lý.")

        updated = await self._apply(
            leave,
            {
                "status": outcome.value,
                "decided_by": ObjectId(actor.id),
                "decided_at": utcnow(),
                "decision_note": (note or "").strip() or None,
            },
        )
        action = audit_actions.LEAVE_APPROVE if outcome == LeaveStatus.APPROVED else audit_actions.LEAVE_REJECT
        await self._record(actor, action, leave, leave["status"], outcome.value)
        return await self._to_out(updated, owner)

    async def _load_visible(self, actor: AuthUser, leave_id: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
        """Nạp đơn và chủ đơn; đơn người gọi không được phép xem thì coi như không tồn tại (404)."""
        leave = await self._leaves.get_by_id(parse_object_id(leave_id, "Đơn nghỉ"))
        if leave is None:
            raise not_found("Đơn nghỉ")
        owner = await self._employees.get_by_id(leave["employee_id"])
        owner_manager_id = to_str_id(owner.get("manager_id")) if owner else None
        if not can_view_leave(actor.role, actor.id, str(leave["employee_id"]), owner_manager_id):
            raise not_found("Đơn nghỉ")
        return leave, owner

    async def _apply(self, leave: dict[str, Any], fields: dict[str, Any]) -> dict[str, Any]:
        updated = await self._leaves.update(leave["_id"], {**fields, "updated_at": utcnow()})
        if updated is None:
            raise not_found("Đơn nghỉ")
        return updated

    async def _record(self, actor: AuthUser, action: str, leave: dict[str, Any], before: str, after: str) -> None:
        await self._audit.record(
            actor_id=actor.id,
            action=action,
            resource="leave",
            resource_id=str(leave["_id"]),
            changes={"status": {"from": before, "to": after}},
        )

    @staticmethod
    def _people_in(docs: list[dict[str, Any]]) -> set[ObjectId]:
        """Mọi nhân viên xuất hiện trong các đơn: chủ đơn, người duyệt, người hủy (để tra tên một lần)."""
        people: set[ObjectId] = set()
        for doc in docs:
            for key in ("employee_id", "decided_by", "cancelled_by"):
                if doc.get(key):
                    people.add(doc[key])
        return people

    async def _to_out(self, doc: dict[str, Any], owner: dict[str, Any] | None) -> LeaveOut:
        names = await self._names_of(self._people_in([doc]))
        if owner is not None:
            names.setdefault(owner["_id"], owner["full_name"])
        return to_leave_out(doc, names, self._today().isoformat())

    async def _names_of(self, employee_ids: set[ObjectId]) -> dict[ObjectId, str]:
        return {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many(employee_ids)}
