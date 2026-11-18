"""Nghiệp vụ nhân viên: liệt kê theo phạm vi, tạo, xem, cập nhật (docs/spec.md §3.2, §2).

Router đã chặn theo vai trò thô (`require_roles`); module này kiểm tra phạm vi chi tiết và ràng buộc dữ liệu.
"""

import asyncio
from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.core.errors import duplicate_unique, forbidden_role, forbidden_scope, not_found, validation_error
from app.core.password_policy import validate_password_policy
from app.core.principal import AuthUser
from app.core.roles import Role
from app.core.security import hash_password
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.departments.repository import DepartmentRepository
from app.features.employees.factory import new_employee_document
from app.features.employees.mappers import to_employee_out
from app.features.employees.permissions import can_assign_role, can_modify_account, can_view_employee
from app.features.employees.queries import build_employee_query
from app.features.employees.repository import EmployeeRepository
from app.features.schedules.repository import ScheduleRepository
from app.features.employees.schemas import (
    EmployeeCreate,
    EmployeeListQuery,
    EmployeeOut,
    EmployeeUpdate,
    EmploymentStatus,
)
from app.shared.audit_diff import diff_changes
from app.shared.mongo_errors import duplicate_field
from app.shared.object_id import parse_object_id, to_object_id
from app.shared.pagination import Page, PageParams

_DUPLICATE_MESSAGES = {
    "email": "Email đã được sử dụng.",
    "employee_code": "Mã nhân viên đã tồn tại.",
}


class EmployeeService:
    """Nghiệp vụ nhân viên; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        employees: EmployeeRepository,
        departments: DepartmentRepository,
        schedules: ScheduleRepository,
        audit: AuditLogger,
    ) -> None:
        self._employees = employees
        self._departments = departments
        self._schedules = schedules
        self._audit = audit

    async def list_employees(
        self, actor: AuthUser, filters: EmployeeListQuery, params: PageParams
    ) -> Page[EmployeeOut]:
        """Danh sách theo phạm vi: HR/ADMIN toàn công ty, MANAGER chỉ nhân viên trực tiếp của mình."""
        manager_id = to_object_id(filters.manager_id)
        if actor.role == Role.MANAGER:
            # Ghi đè bộ lọc client: manager không được nhìn ra ngoài nhóm của mình.
            manager_id = ObjectId(actor.id)
        elif actor.role not in (Role.ADMIN, Role.HR):
            raise forbidden_role()

        query = build_employee_query(
            department_id=to_object_id(filters.department_id),
            manager_id=manager_id,
            status=filters.status.value if filters.status else None,
            text=filters.q,
        )
        docs, total = await self._employees.search(query, params.skip, params.limit)
        return Page.build([to_employee_out(doc) for doc in docs], params, total)

    async def get_employee(self, actor: AuthUser, employee_id: str) -> EmployeeOut:
        """Xem một nhân viên; ngoài phạm vi trả 404 (ẩn sự tồn tại, docs/spec.md §8.2)."""
        target = await self._get_or_404(employee_id)
        if not can_view_employee(actor, target):
            raise not_found("Nhân viên")
        return to_employee_out(target)

    async def create_employee(self, actor: AuthUser, data: EmployeeCreate) -> EmployeeOut:
        """Tạo nhân viên với mật khẩu tạm; bắt buộc đổi mật khẩu ở lần đăng nhập đầu."""
        if not can_assign_role(actor.role, data.role):
            raise forbidden_role("Bạn không có quyền cấp vai trò này.")
        validate_password_policy(data.password)
        department_id = to_object_id(data.department_id)
        manager_id = to_object_id(data.manager_id)
        schedule_id = to_object_id(data.schedule_id)
        await self._validate_references(department_id, manager_id)
        await self._validate_schedule(schedule_id)

        password_hash = await asyncio.to_thread(hash_password, data.password)  # Argon2 tốn CPU, tránh chặn event loop
        document = new_employee_document(
            employee_code=data.employee_code,
            full_name=data.full_name,
            email=data.email,
            password_hash=password_hash,
            role=data.role,
            now=utcnow(),
            department_id=department_id,
            manager_id=manager_id,
            schedule_id=schedule_id,
            position=data.position,
            hire_date=data.hire_date.isoformat() if data.hire_date else None,
        )
        try:
            created = await self._employees.insert(document)
        except DuplicateKeyError as exc:
            field = duplicate_field(exc)
            raise duplicate_unique(field, _DUPLICATE_MESSAGES.get(field, "Dữ liệu bị trùng.")) from exc

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.EMPLOYEE_CREATE,
            resource="employee",
            resource_id=str(created["_id"]),
            changes={"employee_code": {"to": created["employee_code"]}, "role": {"to": created["role"]}},
        )
        return to_employee_out(created)

    async def update_employee(self, actor: AuthUser, employee_id: str, data: EmployeeUpdate) -> EmployeeOut:
        """Cập nhật hồ sơ; kiểm tra quyền sửa tài khoản, quyền cấp vai trò và các tham chiếu."""
        target = await self._get_or_404(employee_id)
        if not can_modify_account(actor.role, Role(target["role"])):
            raise forbidden_role("Bạn không có quyền sửa tài khoản này.")

        changes = data.model_dump(exclude_unset=True, mode="json")
        if not changes:
            return to_employee_out(target)

        self._guard_self_changes(actor, target, changes)
        new_role = changes.get("role")
        if new_role is not None and new_role != target["role"] and not can_assign_role(actor.role, Role(new_role)):
            raise forbidden_role("Bạn không có quyền cấp vai trò này.")

        fields = self._to_storage_fields(changes)
        await self._validate_references(fields.get("department_id"), fields.get("manager_id"), self_id=target["_id"])
        await self._validate_schedule(fields.get("schedule_id"))

        audit_changes = diff_changes(target, fields)
        fields["updated_at"] = utcnow()
        try:
            updated = await self._employees.update(target["_id"], fields)
        except DuplicateKeyError as exc:
            field = duplicate_field(exc)
            raise duplicate_unique(field, _DUPLICATE_MESSAGES.get(field, "Dữ liệu bị trùng.")) from exc
        if updated is None:
            raise not_found("Nhân viên")

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.EMPLOYEE_UPDATE,
            resource="employee",
            resource_id=str(target["_id"]),
            changes=audit_changes,
        )
        return to_employee_out(updated)

    # --- Hàm phụ ---

    async def _get_or_404(self, employee_id: str) -> dict[str, Any]:
        target = await self._employees.get_by_id(parse_object_id(employee_id, "Nhân viên"))
        if target is None:
            raise not_found("Nhân viên")
        return target

    @staticmethod
    def _guard_self_changes(actor: AuthUser, target: dict[str, Any], changes: dict[str, Any]) -> None:
        """Chặn tự đổi vai trò/trạng thái của chính mình (tránh tự khóa hoặc tự nâng quyền) và tự làm quản lý của mình."""
        is_self = str(target["_id"]) == actor.id
        if is_self and ("role" in changes or "status" in changes):
            raise forbidden_scope("Bạn không thể tự đổi vai trò hoặc trạng thái của chính mình.")
        if changes.get("manager_id") == str(target["_id"]):
            raise validation_error("Nhân viên không thể là quản lý của chính mình.", {"field": "manager_id"})

    @staticmethod
    def _to_storage_fields(changes: dict[str, Any]) -> dict[str, Any]:
        """Đổi các trường tham chiếu từ chuỗi sang ObjectId để lưu DB."""
        fields = dict(changes)
        for key in ("department_id", "manager_id", "schedule_id"):
            if key in fields:
                fields[key] = to_object_id(fields[key])
        return fields

    async def _validate_schedule(self, schedule_id: ObjectId | None) -> None:
        """Lịch làm việc riêng (nếu có) phải tồn tại và đang hoạt động."""
        if schedule_id is None:
            return
        schedule = await self._schedules.get_by_id(schedule_id)
        if schedule is None or not schedule.get("is_active", False):
            raise validation_error("Lịch làm việc không tồn tại hoặc đã ngừng sử dụng.", {"field": "schedule_id"})

    async def _validate_references(
        self,
        department_id: ObjectId | None,
        manager_id: ObjectId | None,
        self_id: ObjectId | None = None,
    ) -> None:
        """Phòng ban phải tồn tại và đang hoạt động; quản lý phải là nhân viên đang làm việc."""
        if department_id is not None:
            department = await self._departments.get_by_id(department_id)
            if department is None or not department.get("is_active", False):
                raise validation_error("Phòng ban không tồn tại hoặc đã ngừng hoạt động.", {"field": "department_id"})
        if manager_id is not None and manager_id != self_id:
            manager = await self._employees.get_by_id(manager_id)
            if manager is None or manager["status"] != EmploymentStatus.ACTIVE.value:
                raise validation_error("Quản lý không tồn tại hoặc đã nghỉ việc.", {"field": "manager_id"})
