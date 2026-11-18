"""Nghiệp vụ phòng ban: tạo, xem, liệt kê, cập nhật/lưu trữ (docs/spec.md §3.3).

Router đã giới hạn vai trò HR/ADMIN; phòng ban không có phạm vi theo người dùng.
"""

from typing import Any

from bson import ObjectId
from pymongo.errors import DuplicateKeyError

from app.core.errors import conflict, duplicate_unique, not_found, validation_error
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.departments.mappers import to_department_out
from app.features.departments.repository import DepartmentRepository
from app.features.departments.schemas import DepartmentCreate, DepartmentListQuery, DepartmentOut, DepartmentUpdate
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.shared.audit_diff import diff_changes
from app.shared.object_id import parse_object_id, to_object_id
from app.shared.pagination import Page, PageParams


class DepartmentService:
    """Nghiệp vụ phòng ban; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        departments: DepartmentRepository,
        employees: EmployeeRepository,
        audit: AuditLogger,
    ) -> None:
        self._departments = departments
        self._employees = employees
        self._audit = audit

    async def list_departments(self, filters: DepartmentListQuery, params: PageParams) -> Page[DepartmentOut]:
        docs, total = await self._departments.search(
            is_active=filters.is_active, text=filters.q, skip=params.skip, limit=params.limit
        )
        return Page.build([to_department_out(doc) for doc in docs], params, total)

    async def get_department(self, department_id: str) -> DepartmentOut:
        return to_department_out(await self._get_or_404(department_id))

    async def create_department(self, actor: AuthUser, data: DepartmentCreate) -> DepartmentOut:
        """Tạo phòng ban; `code` phải duy nhất, quản lý (nếu có) phải là nhân viên đang làm việc."""
        manager_id = to_object_id(data.manager_id)
        await self._validate_manager(manager_id)

        now = utcnow()
        document = {
            "code": data.code,
            "name": data.name,
            "manager_id": manager_id,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        try:
            created = await self._departments.insert(document)
        except DuplicateKeyError as exc:
            raise duplicate_unique("code", "Mã phòng ban đã tồn tại.") from exc

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.DEPARTMENT_CREATE,
            resource="department",
            resource_id=str(created["_id"]),
            changes={"code": {"to": created["code"]}, "name": {"to": created["name"]}},
        )
        return to_department_out(created)

    async def update_department(
        self, actor: AuthUser, department_id: str, data: DepartmentUpdate
    ) -> DepartmentOut:
        """Cập nhật phòng ban. Không cho lưu trữ khi còn nhân viên đang làm việc (docs/spec.md §3.3)."""
        target = await self._get_or_404(department_id)
        changes = data.model_dump(exclude_unset=True, mode="json")
        if not changes:
            return to_department_out(target)

        fields = dict(changes)
        if "manager_id" in fields:
            fields["manager_id"] = to_object_id(fields["manager_id"])
            await self._validate_manager(fields["manager_id"])

        if fields.get("is_active") is False and target.get("is_active", True):
            active_count = await self._employees.count_active_in_department(target["_id"])
            if active_count > 0:
                raise conflict(
                    "DEPARTMENT_HAS_ACTIVE_EMPLOYEES",
                    f"Không thể lưu trữ phòng ban khi còn {active_count} nhân viên đang làm việc.",
                )

        audit_changes = diff_changes(target, fields)
        fields["updated_at"] = utcnow()
        updated = await self._departments.update(target["_id"], fields)
        if updated is None:
            raise not_found("Phòng ban")

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.DEPARTMENT_UPDATE,
            resource="department",
            resource_id=str(target["_id"]),
            changes=audit_changes,
        )
        return to_department_out(updated)

    # --- Hàm phụ ---

    async def _get_or_404(self, department_id: str) -> dict[str, Any]:
        target = await self._departments.get_by_id(parse_object_id(department_id, "Phòng ban"))
        if target is None:
            raise not_found("Phòng ban")
        return target

    async def _validate_manager(self, manager_id: ObjectId | None) -> None:
        """Quản lý phòng ban (nếu có) phải tồn tại và đang làm việc."""
        if manager_id is None:
            return
        manager = await self._employees.get_by_id(manager_id)
        if manager is None or manager["status"] != EmploymentStatus.ACTIVE.value:
            raise validation_error("Quản lý không tồn tại hoặc đã nghỉ việc.", {"field": "manager_id"})
