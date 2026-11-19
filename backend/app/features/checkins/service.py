"""Nghiệp vụ Daily Check-in: xem hôm nay, xác nhận, lịch sử, trạng thái cả nhóm (docs/spec.md §3.5, §8.1, §10).

Server quyết định mọi thứ: nhân viên lấy từ phiên đăng nhập, ngày/giờ lấy từ đồng hồ máy chủ, đúng giờ hay trễ do server tính.
Xác nhận idempotent: gọi lại cùng ngày trả bản ghi đầu tiên (`already_confirmed = true`), kể cả khi hai request chạy song song
(unique index `employee_id + business_date + shift_id` là chốt chặn cuối).
"""

from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.core.business_time import to_business_date
from app.core.config import Settings
from app.core.errors import AppError, unauthenticated
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.checkins.mappers import build_task_snapshot, summarize, to_checkin_out, to_team_status_item
from app.features.checkins.queries import build_history_query, sort_key
from app.features.checkins.repository import CheckinRepository
from app.features.checkins.schemas import (
    DEFAULT_SHIFT_ID,
    CheckinOut,
    CheckinStatus,
    ConfirmResponse,
    ExemptReason,
    HistoryQuery,
    TeamStatusOut,
    TeamStatusQuery,
    TodayOut,
)
from app.features.checkins.status_resolver import ResolvedStatus, StatusResolver
from app.features.employees.queries import build_employee_query
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.employees.scope import team_employee_ids, visible_employee_ids
from app.features.tasks.mappers import task_people_ids, to_task_out
from app.features.tasks.repository import TaskRepository
from app.shared.object_id import to_object_id
from app.shared.pagination import Page, PageParams

_EXEMPT_MESSAGES = {
    ExemptReason.INACTIVE: "Tài khoản của bạn đã ngừng hoạt động nên không cần xác nhận.",
    ExemptReason.HOLIDAY: "Hôm nay là ngày lễ của công ty nên bạn không cần xác nhận.",
    ExemptReason.NOT_WORKING_DAY: "Hôm nay không phải ngày làm việc theo lịch của bạn nên không cần xác nhận.",
    ExemptReason.LEAVE: "Bạn đang nghỉ phép đã được duyệt nên không cần xác nhận.",
}


def _truncate_to_millis(moment: datetime) -> datetime:
    """MongoDB lưu thời gian đến mili giây; cắt trước khi lưu để giá trị trả về luôn khớp giá trị đọc lại sau này."""
    return moment.replace(microsecond=moment.microsecond // 1000 * 1000)


class CheckinService:
    """Nghiệp vụ check-in; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        checkins: CheckinRepository,
        employees: EmployeeRepository,
        tasks: TaskRepository,
        resolver: StatusResolver,
        settings: Settings,
    ) -> None:
        self._checkins = checkins
        self._employees = employees
        self._tasks = tasks
        self._resolver = resolver
        self._settings = settings

    async def get_today(self, actor: AuthUser) -> TodayOut:
        """Trạng thái check-in hôm nay của chính người gọi cùng các task đang có hiệu lực."""
        employee = await self._get_self(actor)
        now = utcnow()
        resolved = await self._resolve_self(employee, now)
        iso_date = resolved.business_date

        tasks = await self._tasks.find_in_effect(employee["_id"], iso_date)
        names = {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many(task_people_ids(tasks))}
        checkin = resolved.checkin
        return TodayOut(
            business_date=iso_date,
            timezone=resolved.schedule.timezone,
            now=now,
            deadline_at=resolved.deadline_at,
            status=resolved.resolution.status,
            exempt_reason=resolved.resolution.exempt_reason,
            is_overdue=resolved.resolution.is_overdue,
            confirmed_at=checkin["confirmed_at"] if checkin else None,
            note=checkin.get("note") if checkin else None,
            tasks=[to_task_out(doc, names, iso_date) for doc in tasks],
        )

    async def confirm(self, actor: AuthUser, note: str | None) -> ConfirmResponse:
        """Xác nhận kế hoạch hôm nay (idempotent). Không có nghĩa vụ hôm nay ⇒ lỗi 409 `NOT_REQUIRED_TODAY`."""
        employee = await self._get_self(actor)
        now = _truncate_to_millis(utcnow())
        resolved = await self._resolve_self(employee, now)

        if resolved.checkin is not None:
            return self._response(resolved.checkin, already_confirmed=True)
        reason = resolved.resolution.exempt_reason
        if resolved.resolution.status == CheckinStatus.EXEMPT and reason is not None:
            raise AppError(
                409,
                "NOT_REQUIRED_TODAY",
                _EXEMPT_MESSAGES[reason],
                {"reason": reason.value, "business_date": resolved.business_date},
            )

        status = CheckinStatus.ON_TIME if now <= resolved.deadline_at else CheckinStatus.LATE
        tasks = await self._tasks.find_in_effect(employee["_id"], resolved.business_date)
        document = {
            "employee_id": employee["_id"],
            "business_date": resolved.business_date,
            "shift_id": DEFAULT_SHIFT_ID,
            "timezone": resolved.schedule.timezone,
            "deadline_at": resolved.deadline_at,
            "confirmed_at": now,
            "status": status.value,
            "task_snapshot": build_task_snapshot(tasks),
            "note": note,
            "created_at": now,
            "updated_at": now,
        }
        try:
            created = await self._checkins.insert(document)
        except DuplicateKeyError:
            # Hai request cùng lúc: request đến sau thua ở unique index, trả về bản ghi của request thắng.
            existing = await self._checkins.get(employee["_id"], resolved.business_date)
            if existing is None:
                raise
            return self._response(existing, already_confirmed=True)
        return self._response(created, already_confirmed=False)

    async def list_history(self, actor: AuthUser, filters: HistoryQuery, params: PageParams) -> Page[CheckinOut]:
        """Lịch sử xác nhận trong phạm vi quyền: nhân viên của mình, quản lý nhóm mình, HR/ADMIN tất cả."""
        visible = await visible_employee_ids(actor, self._employees)
        query = build_history_query(
            visible_employee_ids=visible,
            employee_id=to_object_id(filters.employee_id),
            from_date=filters.from_date,
            to_date=filters.to_date,
        )
        if query is None:
            return Page.build([], params, 0)

        docs, total = await self._checkins.search(query, params.skip, params.limit)
        names = {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many({d["employee_id"] for d in docs})}
        return Page.build([to_checkin_out(doc, names.get(doc["employee_id"])) for doc in docs], params, total)

    async def team_status(self, actor: AuthUser, filters: TeamStatusQuery, params: PageParams) -> TeamStatusOut:
        """Trạng thái của từng nhân viên đang làm việc trong phạm vi quyền theo ngày (mặc định hôm nay).

        Dựa trên danh sách nhân viên có nghĩa vụ rồi đối chiếu bản ghi xác nhận, KHÔNG dựa vào việc có document hay không:
        người chưa thao tác chưa có document (docs/spec.md §7.4, TC18).
        """
        now = utcnow()
        business_date = filters.business_date or await self._resolver.default_business_date(now)

        query = build_employee_query(
            department_id=to_object_id(filters.department_id),
            status=EmploymentStatus.ACTIVE.value,
            text=filters.q,
        )
        # Màn nhóm của MANAGER chỉ gồm nhân viên trực tiếp, không gồm chính quản lý (docs/spec.md §2).
        visible = await team_employee_ids(actor, self._employees)
        if visible is not None:
            query["_id"] = {"$in": visible}
        employees = await self._employees.find_many(query)

        resolved = list((await self._resolver.resolve_many(employees, business_date, now)).values())
        summary = summarize([item.resolution.status for item in resolved])  # tổng hợp trước khi lọc theo trạng thái
        if filters.status is not None:
            resolved = [item for item in resolved if item.resolution.status == filters.status]
        resolved.sort(
            key=lambda item: sort_key(item.resolution.status, item.resolution.is_overdue, item.employee["employee_code"])
        )

        page_rows = resolved[params.skip : params.skip + params.limit]
        return TeamStatusOut(
            business_date=business_date.isoformat(),
            summary=summary,
            items=[to_team_status_item(item) for item in page_rows],
            page=params.page,
            limit=params.limit,
            total=len(resolved),
        )

    # --- Hàm phụ ---

    async def _get_self(self, actor: AuthUser) -> dict[str, Any]:
        employee = await self._employees.get_by_id(ObjectId(actor.id))
        if employee is None:
            raise unauthenticated()
        return employee

    async def _resolve_self(self, employee: dict[str, Any], now: datetime) -> ResolvedStatus:
        """Trạng thái hôm nay của một nhân viên; "hôm nay" tính theo múi giờ lịch của chính nhân viên đó."""
        schedules = await self._resolver.schedules_for([employee])
        business_date = to_business_date(now, schedules[employee["_id"]].timezone)
        resolved = await self._resolver.resolve_many([employee], business_date, now, schedules)
        return resolved[employee["_id"]]

    @staticmethod
    def _response(checkin: dict[str, Any], *, already_confirmed: bool) -> ConfirmResponse:
        return ConfirmResponse(
            business_date=checkin["business_date"],
            status=checkin["status"],
            confirmed_at=checkin["confirmed_at"],
            deadline_at=checkin["deadline_at"],
            already_confirmed=already_confirmed,
        )

