"""Test quy tắc phân quyền nhân viên (`permissions.py`, docs/spec.md §2, §8.2, TC10/TC14)."""

from bson import ObjectId

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.employees.permissions import can_assign_role, can_modify_account, can_view_employee


def make_user(role: Role, user_id: ObjectId | None = None) -> AuthUser:
    return AuthUser(
        id=str(user_id or ObjectId()),
        role=role,
        full_name="Người Dùng",
        email="u@example.com",
        department_id=None,
        must_change_password=False,
    )


def test_hr_and_admin_view_anyone() -> None:
    target = {"_id": ObjectId(), "manager_id": None}
    assert can_view_employee(make_user(Role.HR), target)
    assert can_view_employee(make_user(Role.ADMIN), target)


def test_employee_views_only_self() -> None:
    me = ObjectId()
    user = make_user(Role.EMPLOYEE, me)
    assert can_view_employee(user, {"_id": me, "manager_id": None})
    assert not can_view_employee(user, {"_id": ObjectId(), "manager_id": None})


def test_manager_views_direct_reports_and_self_only() -> None:
    manager_id = ObjectId()
    manager = make_user(Role.MANAGER, manager_id)
    assert can_view_employee(manager, {"_id": ObjectId(), "manager_id": manager_id})
    assert can_view_employee(manager, {"_id": manager_id, "manager_id": None})
    assert not can_view_employee(manager, {"_id": ObjectId(), "manager_id": ObjectId()})  # nhóm khác
    assert not can_view_employee(manager, {"_id": ObjectId(), "manager_id": None})


def test_only_admin_assigns_privileged_roles() -> None:
    assert can_assign_role(Role.ADMIN, Role.ADMIN)
    assert can_assign_role(Role.HR, Role.MANAGER)
    assert can_assign_role(Role.HR, Role.EMPLOYEE)
    assert not can_assign_role(Role.HR, Role.ADMIN)
    assert not can_assign_role(Role.HR, Role.HR)
    assert not can_assign_role(Role.MANAGER, Role.EMPLOYEE)


def test_hr_cannot_modify_admin_account() -> None:
    assert can_modify_account(Role.ADMIN, Role.ADMIN)
    assert can_modify_account(Role.HR, Role.EMPLOYEE)
    assert not can_modify_account(Role.HR, Role.ADMIN)
    assert not can_modify_account(Role.EMPLOYEE, Role.EMPLOYEE)
