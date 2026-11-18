"""Quy tắc phân quyền nhân viên (docs/spec.md §2, §8.2). Hàm thuần, không I/O để test dễ.

Phạm vi MVP một cấp: MANAGER chỉ thấy nhân viên có `manager_id` là chính mình (không đệ quy cây tổ chức).
"""

from typing import Any

from app.core.principal import AuthUser
from app.core.roles import HR_ROLES, Role

# Vai trò HR được phép cấp; chỉ ADMIN mới được cấp ADMIN/HR.
_HR_ASSIGNABLE_ROLES = frozenset({Role.EMPLOYEE, Role.MANAGER})


def can_view_employee(actor: AuthUser, target: dict[str, Any]) -> bool:
    """HR/ADMIN xem tất cả; MANAGER xem mình và nhân viên trực tiếp; EMPLOYEE chỉ xem chính mình."""
    if actor.role in HR_ROLES:
        return True
    if str(target["_id"]) == actor.id:
        return True
    manager_id = target.get("manager_id")
    return actor.role == Role.MANAGER and manager_id is not None and str(manager_id) == actor.id


def can_assign_role(actor_role: Role, new_role: Role) -> bool:
    """ADMIN cấp mọi vai trò; HR chỉ cấp EMPLOYEE/MANAGER; vai trò khác không được cấp."""
    if actor_role == Role.ADMIN:
        return True
    return actor_role == Role.HR and new_role in _HR_ASSIGNABLE_ROLES


def can_modify_account(actor_role: Role, target_role: Role) -> bool:
    """ADMIN sửa mọi tài khoản; HR không được sửa tài khoản ADMIN; vai trò khác không được sửa hồ sơ người khác."""
    if actor_role == Role.ADMIN:
        return True
    return actor_role == Role.HR and target_role != Role.ADMIN
