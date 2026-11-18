"""Quy tắc phân quyền nghỉ phép (docs/spec.md §2, §8). Hàm thuần, không I/O.

Phạm vi MVP một cấp: MANAGER chỉ duyệt/xem đơn của nhân viên có `manager_id` là mình.
"""

from app.core.roles import HR_ROLES, Role


def can_view_leave(actor_role: Role, actor_id: str, owner_id: str, owner_manager_id: str | None) -> bool:
    """Xem đơn: chủ đơn, HR/ADMIN, hoặc quản lý trực tiếp của chủ đơn."""
    if actor_role in HR_ROLES or actor_id == owner_id:
        return True
    return actor_role == Role.MANAGER and owner_manager_id is not None and owner_manager_id == actor_id


def can_decide_leave(actor_role: Role, actor_id: str, owner_id: str, owner_manager_id: str | None) -> bool:
    """Duyệt/từ chối: HR/ADMIN hoặc quản lý trực tiếp của chủ đơn; không ai được tự duyệt đơn của chính mình."""
    if actor_id == owner_id:
        return False
    if actor_role in HR_ROLES:
        return True
    return actor_role == Role.MANAGER and owner_manager_id is not None and owner_manager_id == actor_id


def can_cancel_leave(actor_role: Role, actor_id: str, owner_id: str) -> bool:
    """Hủy đơn: chủ đơn hoặc HR/ADMIN."""
    return actor_id == owner_id or actor_role in HR_ROLES
