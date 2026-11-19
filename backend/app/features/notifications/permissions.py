"""Phân quyền quản trị thông báo (docs/spec.md §2, §8). Hàm thuần, không I/O.

MANAGER chỉ xem; ADMIN xem toàn bộ và được đổi quy tắc, gửi lại. HR và EMPLOYEE không có quyền ở màn này.
"""

from app.core.roles import Role

VIEW_ROLES = (Role.ADMIN, Role.MANAGER)
MANAGE_ROLES = (Role.ADMIN,)


def can_view_logs(role: Role) -> bool:
    return role in VIEW_ROLES


def can_manage(role: Role) -> bool:
    """Đổi quy tắc nhắc và gửi lại thông báo thất bại."""
    return role in MANAGE_ROLES

