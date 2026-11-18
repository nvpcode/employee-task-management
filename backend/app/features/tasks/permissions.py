"""Quy tắc phân quyền task (docs/spec.md §2, §3.4). Hàm thuần, không I/O.

Phạm vi MVP một cấp: MANAGER chỉ giao/xem task trong nhóm của mình (chính mình + nhân viên trực tiếp).
Nhân viên thường xem task được giao cho mình, tự tạo task cá nhân, và cập nhật tiến độ (trạng thái, tick checklist).
"""

from collections.abc import Collection
from dataclasses import dataclass

from app.core.roles import HR_ROLES, Role


@dataclass(frozen=True)
class TaskScope:
    """Ngữ cảnh quyền của người gọi: vai trò, id và tập nhóm của họ (chính mình + nhân viên trực tiếp, dạng chuỗi)."""

    actor_id: str
    role: Role
    team_ids: frozenset[str]


def can_view_task(scope: TaskScope, creator_id: str, assignee_ids: Collection[str]) -> bool:
    """Xem task: HR/ADMIN tất cả; MANAGER nếu mình tạo hoặc có người trong nhóm phụ trách; EMPLOYEE nếu mình tạo/được giao."""
    if scope.role in HR_ROLES:
        return True
    if creator_id == scope.actor_id:
        return True
    if scope.role == Role.MANAGER:
        return any(assignee in scope.team_ids for assignee in assignee_ids)
    return scope.actor_id in assignee_ids


def can_assign_to(scope: TaskScope, assignee_ids: Collection[str]) -> bool:
    """Được giao task cho những người này không: HR/ADMIN ai cũng được; MANAGER trong nhóm; EMPLOYEE chỉ cho chính mình."""
    if scope.role in HR_ROLES:
        return True
    allowed = scope.team_ids if scope.role == Role.MANAGER else frozenset({scope.actor_id})
    return all(assignee in allowed for assignee in assignee_ids)


def can_edit_task(scope: TaskScope, creator_id: str, assignee_ids: Collection[str]) -> bool:
    """Sửa nội dung (tiêu đề, mô tả, người phụ trách, hạn...): HR/ADMIN; người tạo trong phạm vi giao của mình; MANAGER của nhóm."""
    if scope.role in HR_ROLES:
        return True
    if scope.role == Role.MANAGER:
        return creator_id == scope.actor_id or (bool(assignee_ids) and can_assign_to(scope, assignee_ids))
    # EMPLOYEE chỉ sửa được task cá nhân do chính mình tạo và chỉ giao cho mình.
    return creator_id == scope.actor_id and can_assign_to(scope, assignee_ids)


def can_update_progress(scope: TaskScope, creator_id: str, assignee_ids: Collection[str]) -> bool:
    """Cập nhật tiến độ (đổi trạng thái, tick checklist): người được giao, hoặc ai có quyền sửa nội dung."""
    return scope.actor_id in assignee_ids or can_edit_task(scope, creator_id, assignee_ids)
