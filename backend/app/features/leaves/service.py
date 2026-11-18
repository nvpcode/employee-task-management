"""Nghiệp vụ nghỉ phép: tạo đơn, liệt kê theo phạm vi, duyệt/từ chối, hủy (docs/spec.md §3.6, §8).

Quyết định MVP: duyệt một bước, do quản lý trực tiếp hoặc HR/ADMIN; không ai tự duyệt đơn của chính mình.
Chỉ đơn ĐÃ DUYỆT mới làm nhân viên được miễn check-in (xem `checkins/status_resolver.py`).
"""

from typing import Any

from bson import ObjectId

from app.core.errors import conflict, forbidden_role, forbidden_scope, not_found, validation_error
from app.core.principal import AuthUser
from app.core.roles import HR_ROLES
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.employees.scope import visible_employee_ids
from app.features.leaves.mappers import to_leave_out
from app.features.leaves.permissions import can_cancel_leave, can_decide_leave, can_view_leave
from app.features.leaves.queries import build_leave_query
from app.features.leaves.repository import LeaveRepository
from app.features.leaves.rules import LeaveRange, ranges_conflict
from app.features.leaves.schemas import DayPart, LeaveCreate, LeaveListQuery, LeaveOut, LeaveStatus
from app.shared.object_id import parse_object_id, to_object_id, to_str_id
from app.shared.pagination import Page, PageParams


class LeaveService:
    """Nghiệp vụ nghỉ phép; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(self, leaves: LeaveRepository, employees: EmployeeRepository, audit: AuditLogger) -> None:
        self._leaves = leaves
        self._employees = employees
        self._audit = audit

    async def create_leave(self, actor: AuthUser, data: LeaveCreate) -> LeaveOut:
        """Tạo đơn nghỉ ở trạng thái chờ duyệt. Từ chối nếu trùng thời gian với đơn đang chờ/đã duyệt của cùng người."""
        owner_id = to_object_id(data.employee_id) or ObjectId(actor.id)
        if str(owner_id) != actor.id and actor.role not in HR_ROLES:
            raise forbidden_role("Chỉ Nhân sự hoặc Quản trị viên được tạo đơn nghỉ hộ người khác.")
        owner = await self._employees.get_by_id(owner_id)
        if owner is None or owner["status"] != EmploymentStatus.ACTIVE.value:
            raise validation_error("Nhân viên không tồn tại hoặc đã nghỉ việc.", {"field": "employee_id"})

        new_range = LeaveRange(data.from_date.isoformat(), data.to_date.isoformat(), data.day_part)
        for existing in await self._leaves.find_active_overlapping(owner_id, new_range.from_date, new_range.to_date):
            existing_range = LeaveRange(existing["from_date"], existing["to_date"], DayPart(existing["day_part"]))
            if ranges_conflict(new_range, existing_range):
                raise conflict("LEAVE_CONFLICT", "Đã có đơn nghỉ trùng thời gian với đơn này.")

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
        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.LEAVE_CREATE,
            resource="leave",
            resource_id=str(created["_id"]),
            changes={
                "employee_id": {"to": str(owner_id)},
                "from_date": {"to": created["from_date"]},
                "to_date": {"to": created["to_date"]},
                "day_part": {"to": created["day_part"]},
            },
        )
        return to_leave_out(created, owner["full_name"])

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
        names = await self._names_of({doc["employee_id"] for doc in docs})
        return Page.build([to_leave_out(doc, names.get(doc["employee_id"])) for doc in docs], params, total)

    async def approve(self, actor: AuthUser, leave_id: str, note: str | None) -> LeaveOut:
        return await self._decide(actor, leave_id, LeaveStatus.APPROVED, note)

    async def reject(self, actor: AuthUser, leave_id: str, note: str | None) -> LeaveOut:
        return await self._decide(actor, leave_id, LeaveStatus.REJECTED, note)

    async def cancel(self, actor: AuthUser, leave_id: str) -> LeaveOut:
        """Hủy đơn đang chờ hoặc đã duyệt (chủ đơn hoặc HR/ADMIN). Đơn đã bị từ chối/hủy thì không hủy lại."""
        leave, owner = await self._load_visible(actor, leave_id)
        if not can_cancel_leave(actor.role, actor.id, str(leave["employee_id"])):
            raise forbidden_scope("Bạn không thể hủy đơn này.")
        if leave["status"] not in (LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value):
            raise conflict("LEAVE_NOT_CANCELLABLE", "Chỉ hủy được đơn đang chờ duyệt hoặc đã duyệt.")

        updated = await self._apply(leave, {"status": LeaveStatus.CANCELLED.value})
        await self._record(actor, audit_actions.LEAVE_CANCEL, leave, leave["status"], LeaveStatus.CANCELLED.value)
        return to_leave_out(updated, owner["full_name"] if owner else None)

    # --- Hàm phụ ---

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
                "decision_note": note,
            },
        )
        action = audit_actions.LEAVE_APPROVE if outcome == LeaveStatus.APPROVED else audit_actions.LEAVE_REJECT
        await self._record(actor, action, leave, leave["status"], outcome.value)
        return to_leave_out(updated, owner["full_name"] if owner else None)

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

    async def _names_of(self, employee_ids: set[ObjectId]) -> dict[ObjectId, str]:
        return {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many(employee_ids)}
