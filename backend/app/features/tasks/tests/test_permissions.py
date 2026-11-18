"""Test phân quyền task (`permissions.py`, docs/spec.md §2, §3.4, TC10)."""

from app.core.roles import Role
from app.features.tasks.permissions import (
    TaskScope,
    can_assign_to,
    can_edit_task,
    can_update_progress,
    can_view_task,
)

ME, REPORT, STRANGER, MANAGER_X = "me", "report", "stranger", "manager-x"


def scope(role: Role, *team: str) -> TaskScope:
    """Phạm vi của người gọi `ME`; nhóm luôn gồm chính mình cộng các thành viên truyền thêm."""
    return TaskScope(actor_id=ME, role=role, team_ids=frozenset({ME, *team}))


# --- HR / ADMIN ---


def test_hr_and_admin_do_everything() -> None:
    for role in (Role.HR, Role.ADMIN):
        s = scope(role)
        assert can_view_task(s, STRANGER, [STRANGER])
        assert can_assign_to(s, [STRANGER, REPORT])
        assert can_edit_task(s, STRANGER, [STRANGER])


# --- EMPLOYEE ---


def test_employee_views_assigned_or_created_tasks_only() -> None:
    s = scope(Role.EMPLOYEE)
    assert can_view_task(s, STRANGER, [ME])  # được giao
    assert can_view_task(s, ME, [ME])  # tự tạo
    assert not can_view_task(s, STRANGER, [STRANGER])  # TC10: task của người khác


def test_employee_assigns_only_to_self() -> None:
    s = scope(Role.EMPLOYEE)
    assert can_assign_to(s, [ME])
    assert not can_assign_to(s, [ME, STRANGER])
    assert not can_assign_to(s, [STRANGER])


def test_employee_edits_only_own_personal_tasks() -> None:
    s = scope(Role.EMPLOYEE)
    assert can_edit_task(s, ME, [ME])  # task cá nhân
    assert not can_edit_task(s, STRANGER, [ME])  # task quản lý giao: chỉ cập nhật tiến độ
    assert not can_edit_task(s, ME, [ME, STRANGER])  # đã giao thêm người khác


def test_assignee_can_update_progress_but_not_edit_content() -> None:
    s = scope(Role.EMPLOYEE)
    assert can_update_progress(s, STRANGER, [ME])
    assert not can_edit_task(s, STRANGER, [ME])
    assert not can_update_progress(s, STRANGER, [STRANGER])


# --- MANAGER ---


def test_manager_views_tasks_involving_own_team() -> None:
    s = scope(Role.MANAGER, REPORT)
    assert can_view_task(s, STRANGER, [REPORT])
    assert can_view_task(s, ME, [STRANGER])  # tự tạo
    assert not can_view_task(s, STRANGER, [STRANGER])  # TC14: ngoài nhóm


def test_manager_assigns_within_team_only() -> None:
    s = scope(Role.MANAGER, REPORT)
    assert can_assign_to(s, [REPORT, ME])
    assert not can_assign_to(s, [REPORT, STRANGER])


def test_manager_edits_own_created_or_fully_in_team_tasks() -> None:
    s = scope(Role.MANAGER, REPORT)
    assert can_edit_task(s, ME, [STRANGER])
    assert can_edit_task(s, MANAGER_X, [REPORT])  # task của nhóm mình do người khác tạo
    assert not can_edit_task(s, MANAGER_X, [REPORT, STRANGER])  # có người ngoài nhóm
    assert not can_edit_task(s, MANAGER_X, [])
