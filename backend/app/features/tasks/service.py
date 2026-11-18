"""Nghiệp vụ task: tạo, liệt kê theo phạm vi, xem, sửa, cập nhật checklist (docs/spec.md §3.4).

Hai mức quyền ghi: SỬA NỘI DUNG (tiêu đề, người phụ trách, hạn...) cần quyền quản lý task; CẬP NHẬT TIẾN ĐỘ (đổi trạng thái,
tick checklist) mở cho cả người được giao. Task ngoài tầm nhìn trả 404 (ẩn sự tồn tại, docs/spec.md §8.2).
"""

import uuid
from typing import Any

from bson import ObjectId

from app.core.business_time import to_business_date
from app.core.config import Settings
from app.core.errors import forbidden_scope, not_found, validation_error
from app.core.principal import AuthUser
from app.core.roles import Role
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.departments.repository import DepartmentRepository
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.employees.scope import visible_employee_ids
from app.features.tasks.mappers import task_people_ids, to_task_out
from app.features.tasks.permissions import (
    TaskScope,
    can_assign_to,
    can_edit_task,
    can_update_progress,
    can_view_task,
)
from app.features.tasks.queries import build_scope_clause, build_task_query
from app.features.tasks.repository import TaskRepository
from app.features.tasks.schemas import (
    ChecklistItemIn,
    ChecklistReplace,
    TaskCreate,
    TaskListQuery,
    TaskOut,
    TaskStatus,
    TaskUpdate,
)
from app.shared.audit_diff import diff_changes
from app.shared.object_id import parse_object_id, to_object_id
from app.shared.pagination import Page, PageParams

_PROGRESS_FIELDS = {"status"}  # trường mà người được giao (không có quyền sửa nội dung) cũng được đổi


def normalize_checklist(items: list[ChecklistItemIn]) -> list[dict[str, Any]]:
    """Gán id cho mục mới và kiểm tra không có hai mục trùng id. Hàm thuần (id sinh ngẫu nhiên cho mục chưa có id)."""
    result: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in items:
        item_id = item.id or uuid.uuid4().hex[:12]
        if item_id in seen:
            raise validation_error("Hai mục checklist trùng mã.", {"field": "items"})
        seen.add(item_id)
        result.append({"id": item_id, "title": item.title, "done": item.done})
    return result


def checklist_structure(items: list[dict[str, Any]]) -> list[tuple[str, str]]:
    """Cấu trúc checklist không tính trạng thái tick: danh sách `(id, tiêu đề)` theo thứ tự. Hàm thuần để so sánh."""
    return [(item["id"], item["title"]) for item in items]


class TaskService:
    """Nghiệp vụ task; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        tasks: TaskRepository,
        employees: EmployeeRepository,
        departments: DepartmentRepository,
        audit: AuditLogger,
        settings: Settings,
    ) -> None:
        self._tasks = tasks
        self._employees = employees
        self._departments = departments
        self._audit = audit
        self._settings = settings

    async def create_task(self, actor: AuthUser, data: TaskCreate) -> TaskOut:
        """Tạo task. Nhân viên thường bỏ trống người phụ trách là giao cho chính mình (task cá nhân)."""
        scope = await self._scope(actor)
        assignee_ids = data.assignee_ids or ([actor.id] if actor.role == Role.EMPLOYEE else [])
        if not assignee_ids:
            raise validation_error("Cần chọn ít nhất một người phụ trách.", {"field": "assignee_ids"})
        if not can_assign_to(scope, assignee_ids):
            raise forbidden_scope("Bạn không thể giao việc cho người này.")
        await self._validate_assignees(assignee_ids)
        department_id = to_object_id(data.department_id)
        await self._validate_department(department_id)

        now = utcnow()
        document = {
            "title": data.title,
            "description": data.description,
            "creator_id": ObjectId(actor.id),
            "assignee_ids": [ObjectId(value) for value in assignee_ids],
            "department_id": department_id,
            "priority": data.priority.value,
            "status": TaskStatus.TODO.value,
            "start_date": data.start_date.isoformat() if data.start_date else None,
            "due_date": data.due_date.isoformat() if data.due_date else None,
            "labels": data.labels,
            "checklist_items": normalize_checklist(data.checklist),
            "created_at": now,
            "updated_at": now,
        }
        created = await self._tasks.insert(document)
        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.TASK_CREATE,
            resource="task",
            resource_id=str(created["_id"]),
            changes={"title": {"to": created["title"]}, "assignee_ids": {"to": assignee_ids}},
        )
        return await self._to_out(created)

    async def list_tasks(self, actor: AuthUser, filters: TaskListQuery, params: PageParams) -> Page[TaskOut]:
        """Danh sách theo phạm vi quyền kết hợp bộ lọc."""
        scope = await self._scope(actor)
        scope_clause = build_scope_clause(actor.role, ObjectId(actor.id), [ObjectId(v) for v in scope.team_ids])
        query = build_task_query(
            scope_clause=scope_clause,
            today_iso=self._today_iso(),
            assignee_id=ObjectId(actor.id) if filters.mine else to_object_id(filters.assignee_id),
            department_id=to_object_id(filters.department_id),
            status=filters.status.value if filters.status else None,
            priority=filters.priority.value if filters.priority else None,
            overdue=filters.overdue,
            text=filters.q,
        )
        docs, total = await self._tasks.search(query, params.skip, params.limit)
        names = await self._names(task_people_ids(docs))
        today = self._today_iso()
        return Page.build([to_task_out(doc, names, today) for doc in docs], params, total)

    async def get_task(self, actor: AuthUser, task_id: str) -> TaskOut:
        task, _ = await self._load_visible(actor, task_id)
        return await self._to_out(task)

    async def update_task(self, actor: AuthUser, task_id: str, data: TaskUpdate) -> TaskOut:
        """Sửa task. Chỉ đổi `status` cần quyền cập nhật tiến độ; mọi thay đổi khác cần quyền sửa nội dung."""
        task, scope = await self._load_visible(actor, task_id)
        changes = data.model_dump(exclude_unset=True, mode="json")
        if not changes:
            return await self._to_out(task)

        creator_id, assignee_ids = str(task["creator_id"]), [str(a) for a in task["assignee_ids"]]
        progress_only = set(changes) <= _PROGRESS_FIELDS
        allowed = (
            can_update_progress(scope, creator_id, assignee_ids)
            if progress_only
            else can_edit_task(scope, creator_id, assignee_ids)
        )
        if not allowed:
            raise forbidden_scope("Bạn không có quyền sửa task này.")

        fields = await self._to_storage_fields(scope, changes)
        self._check_date_order(task, fields)
        audit_changes = None if progress_only else diff_changes(task, fields)
        fields["updated_at"] = utcnow()
        updated = await self._tasks.update(task["_id"], fields)
        if updated is None:
            raise not_found("Công việc")

        if audit_changes is not None:
            await self._audit.record(
                actor_id=actor.id,
                action=audit_actions.TASK_UPDATE,
                resource="task",
                resource_id=str(task["_id"]),
                changes=audit_changes,
            )
        return await self._to_out(updated)

    async def replace_checklist(self, actor: AuthUser, task_id: str, data: ChecklistReplace) -> TaskOut:
        """Thay toàn bộ checklist. Chỉ đổi trạng thái tick là cập nhật tiến độ; thêm/xóa/đổi tên mục cần quyền sửa nội dung."""
        task, scope = await self._load_visible(actor, task_id)
        new_items = normalize_checklist(data.items)
        old_items = task.get("checklist_items", [])
        structure_changed = checklist_structure(new_items) != checklist_structure(old_items)

        creator_id, assignee_ids = str(task["creator_id"]), [str(a) for a in task["assignee_ids"]]
        allowed = (
            can_edit_task(scope, creator_id, assignee_ids)
            if structure_changed
            else can_update_progress(scope, creator_id, assignee_ids)
        )
        if not allowed:
            raise forbidden_scope("Bạn không có quyền sửa checklist của task này.")

        updated = await self._tasks.update(task["_id"], {"checklist_items": new_items, "updated_at": utcnow()})
        if updated is None:
            raise not_found("Công việc")
        if structure_changed:
            await self._audit.record(
                actor_id=actor.id,
                action=audit_actions.TASK_UPDATE,
                resource="task",
                resource_id=str(task["_id"]),
                changes={"checklist": {"from": len(old_items), "to": len(new_items)}},
            )
        return await self._to_out(updated)

    # --- Hàm phụ ---

    def _today_iso(self) -> str:
        """Ngày nghiệp vụ hôm nay theo múi giờ công ty, dùng để đánh dấu quá hạn."""
        return to_business_date(utcnow(), self._settings.app_timezone).isoformat()

    async def _scope(self, actor: AuthUser) -> TaskScope:
        visible = await visible_employee_ids(actor, self._employees)
        team = frozenset(str(value) for value in (visible or []))
        return TaskScope(actor_id=actor.id, role=actor.role, team_ids=team)

    async def _load_visible(self, actor: AuthUser, task_id: str) -> tuple[dict[str, Any], TaskScope]:
        task = await self._tasks.get_by_id(parse_object_id(task_id, "Công việc"))
        if task is None:
            raise not_found("Công việc")
        scope = await self._scope(actor)
        if not can_view_task(scope, str(task["creator_id"]), [str(a) for a in task["assignee_ids"]]):
            raise not_found("Công việc")
        return task, scope

    async def _to_out(self, doc: dict[str, Any]) -> TaskOut:
        names = await self._names(task_people_ids([doc]))
        return to_task_out(doc, names, self._today_iso())

    async def _names(self, employee_ids: set[ObjectId]) -> dict[ObjectId, str]:
        return {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many(employee_ids)}

    async def _validate_assignees(self, assignee_ids: list[str]) -> None:
        """Mọi người phụ trách phải tồn tại và đang làm việc."""
        found = await self._employees.get_many(ObjectId(value) for value in assignee_ids)
        active = {str(doc["_id"]) for doc in found if doc["status"] == EmploymentStatus.ACTIVE.value}
        if any(value not in active for value in assignee_ids):
            raise validation_error("Có người phụ trách không tồn tại hoặc đã nghỉ việc.", {"field": "assignee_ids"})

    async def _validate_department(self, department_id: ObjectId | None) -> None:
        if department_id is None:
            return
        department = await self._departments.get_by_id(department_id)
        if department is None or not department.get("is_active", False):
            raise validation_error("Phòng ban không tồn tại hoặc đã ngừng hoạt động.", {"field": "department_id"})

    async def _to_storage_fields(self, scope: TaskScope, changes: dict[str, Any]) -> dict[str, Any]:
        """Kiểm tra tham chiếu rồi đổi các trường id sang ObjectId để lưu."""
        fields = dict(changes)
        if "assignee_ids" in fields:
            if not can_assign_to(scope, fields["assignee_ids"]):
                raise forbidden_scope("Bạn không thể giao việc cho người này.")
            await self._validate_assignees(fields["assignee_ids"])
            fields["assignee_ids"] = [ObjectId(value) for value in fields["assignee_ids"]]
        if "department_id" in fields:
            fields["department_id"] = to_object_id(fields["department_id"])
            await self._validate_department(fields["department_id"])
        return fields

    @staticmethod
    def _check_date_order(task: dict[str, Any], fields: dict[str, Any]) -> None:
        """Sau khi gộp thay đổi, hạn hoàn thành không được trước ngày bắt đầu (kể cả khi chỉ đổi một trong hai)."""
        start = fields["start_date"] if "start_date" in fields else task.get("start_date")
        due = fields["due_date"] if "due_date" in fields else task.get("due_date")
        if start and due and due < start:
            raise validation_error("Hạn hoàn thành không được trước ngày bắt đầu.", {"field": "due_date"})

