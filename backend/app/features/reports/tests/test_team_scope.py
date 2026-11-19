"""Phạm vi màn theo dõi nhóm: MANAGER chỉ gồm nhân viên trực tiếp, `visible_employee_ids` giữ nguyên "mình + nhóm"."""

from typing import Any

from bson import ObjectId

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.employees.scope import team_employee_ids, visible_employee_ids
from app.features.reports.queries import build_report_employee_query


class FakeEmployees:
    """Chỉ giả lập phần `EmployeeRepository` mà `scope.py` dùng."""

    def __init__(self, report_ids: list[ObjectId]) -> None:
        self._report_ids = report_ids

    async def find_ids_by_manager(self, manager_id: ObjectId) -> list[ObjectId]:
        return list(self._report_ids)


def actor(role: Role, employee_id: ObjectId) -> AuthUser:
    return AuthUser(
        id=str(employee_id), role=role, full_name="Người dùng", email="u@example.com",
        department_id=None, must_change_password=False,
    )


def repo(report_ids: list[ObjectId]) -> Any:
    return FakeEmployees(report_ids)


async def test_manager_team_excludes_self() -> None:
    manager, a, b = ObjectId(), ObjectId(), ObjectId()
    ids = await team_employee_ids(actor(Role.MANAGER, manager), repo([a, b]))
    assert ids == [a, b]
    assert manager not in ids


async def test_manager_without_reports_has_empty_team() -> None:
    assert await team_employee_ids(actor(Role.MANAGER, ObjectId()), repo([])) == []


async def test_hr_and_admin_team_is_company_wide() -> None:
    for role in (Role.HR, Role.ADMIN):
        assert await team_employee_ids(actor(role, ObjectId()), repo([ObjectId()])) is None


async def test_employee_team_scope_is_unchanged() -> None:
    me = ObjectId()
    assert await team_employee_ids(actor(Role.EMPLOYEE, me), repo([ObjectId()])) == [me]


async def test_visible_employee_ids_still_includes_manager_for_leaves_and_tasks() -> None:
    manager, a = ObjectId(), ObjectId()
    assert await visible_employee_ids(actor(Role.MANAGER, manager), repo([a])) == [manager, a]
    assert await visible_employee_ids(actor(Role.HR, manager), repo([a])) is None
    assert await visible_employee_ids(actor(Role.EMPLOYEE, manager), repo([a])) == [manager]


async def test_checkin_summary_employee_query_does_not_contain_manager() -> None:
    manager, a = ObjectId(), ObjectId()
    team = await team_employee_ids(actor(Role.MANAGER, manager), repo([a]))
    query = build_report_employee_query(visible_employee_ids=team)
    assert query is not None
    assert query["_id"] == {"$in": [a]}
    # Lọc đích danh chính quản lý ở màn nhóm trả rỗng (None), không lộ ra dòng của họ.
    assert build_report_employee_query(visible_employee_ids=team, employee_id=manager) is None
