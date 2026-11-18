"""Test bộ lọc task, quy tắc quá hạn, chuẩn hóa checklist và schema (`queries.py`, `mappers.py`, `schemas.py`)."""

from datetime import date

import pytest
from bson import ObjectId
from pydantic import ValidationError

from app.core.errors import AppError
from app.core.roles import Role
from app.features.tasks.mappers import is_overdue
from app.features.tasks.queries import build_in_effect_query, build_scope_clause, build_task_query
from app.features.tasks.schemas import ChecklistItemIn, TaskCreate, TaskUpdate
from app.features.tasks.service import checklist_structure, normalize_checklist

TODAY = "2026-11-17"


# --- Bộ lọc ---


def test_hr_scope_is_unrestricted() -> None:
    assert build_scope_clause(Role.HR, ObjectId(), []) == {}
    assert build_task_query(scope_clause={}, today_iso=TODAY) == {}


def test_employee_scope_is_assigned_or_created() -> None:
    me = ObjectId()
    assert build_scope_clause(Role.EMPLOYEE, me, [me]) == {"$or": [{"creator_id": me}, {"assignee_ids": me}]}


def test_manager_scope_covers_team_assignees() -> None:
    me, report = ObjectId(), ObjectId()
    clause = build_scope_clause(Role.MANAGER, me, [me, report])
    assert clause == {"$or": [{"creator_id": me}, {"assignee_ids": {"$in": [me, report]}}]}


def test_filters_are_combined_with_scope_not_overwriting_it() -> None:
    me = ObjectId()
    scope = build_scope_clause(Role.EMPLOYEE, me, [me])
    query = build_task_query(scope_clause=scope, today_iso=TODAY, status="todo", priority="high")
    assert query == {"$and": [scope, {"status": "todo"}, {"priority": "high"}]}


def test_overdue_filter_targets_open_tasks_past_due() -> None:
    clause = build_task_query(scope_clause={}, today_iso=TODAY, overdue=True)["$and"][0]
    assert clause["due_date"] == {"$lt": TODAY, "$ne": None}
    assert set(clause["status"]["$in"]) == {"todo", "in_progress", "blocked"}


def test_title_search_escapes_regex() -> None:
    clause = build_task_query(scope_clause={}, today_iso=TODAY, text="a.b(c)")["$and"][0]
    assert clause["title"]["$regex"] == r"a\.b\(c\)"


def test_in_effect_query_excludes_closed_and_future_tasks() -> None:
    employee = ObjectId()
    query = build_in_effect_query(employee, TODAY)
    assert query["assignee_ids"] == employee
    assert set(query["status"]["$in"]) == {"todo", "in_progress", "blocked"}  # không có done/cancelled
    assert query["$or"] == [{"start_date": None}, {"start_date": {"$lte": TODAY}}]  # task chưa tới ngày bắt đầu bị loại


# --- Quá hạn ---


@pytest.mark.parametrize(
    ("status", "due_date", "expected"),
    [
        ("todo", "2026-11-16", True),
        ("in_progress", "2026-11-16", True),
        ("blocked", "2026-11-01", True),
        ("todo", TODAY, False),  # hôm nay là hạn chót, chưa quá hạn
        ("todo", "2026-11-18", False),
        ("todo", None, False),
        ("done", "2026-11-01", False),  # đã xong thì không quá hạn
        ("cancelled", "2026-11-01", False),
    ],
)
def test_overdue_rule(status: str, due_date: str | None, expected: bool) -> None:
    assert is_overdue({"status": status, "due_date": due_date}, TODAY) is expected


# --- Checklist ---


def test_new_checklist_items_get_ids() -> None:
    items = normalize_checklist([ChecklistItemIn(title="Việc A"), ChecklistItemIn(title="Việc B", done=True)])
    assert all(item["id"] for item in items)
    assert items[0]["id"] != items[1]["id"]
    assert [item["done"] for item in items] == [False, True]


def test_duplicate_checklist_ids_are_rejected() -> None:
    with pytest.raises(AppError) as info:
        normalize_checklist([ChecklistItemIn(id="x", title="A"), ChecklistItemIn(id="x", title="B")])
    assert info.value.code == "VALIDATION_ERROR"


def test_ticking_does_not_change_structure_but_renaming_does() -> None:
    old = [{"id": "a", "title": "Việc A", "done": False}, {"id": "b", "title": "Việc B", "done": False}]
    ticked = [{"id": "a", "title": "Việc A", "done": True}, {"id": "b", "title": "Việc B", "done": False}]
    renamed = [{"id": "a", "title": "Đổi tên", "done": False}, {"id": "b", "title": "Việc B", "done": False}]
    removed = old[:1]
    assert checklist_structure(ticked) == checklist_structure(old)
    assert checklist_structure(renamed) != checklist_structure(old)
    assert checklist_structure(removed) != checklist_structure(old)


# --- Schema ---


def test_create_dedupes_assignees_and_cleans_labels() -> None:
    a, b = str(ObjectId()), str(ObjectId())
    task = TaskCreate(title="  Báo cáo  ", assignee_ids=[a, b, a], labels=[" gấp ", "Gấp", "", "kế toán"])
    assert task.title == "Báo cáo"
    assert task.assignee_ids == [a, b]
    assert task.labels == ["gấp", "kế toán"]


def test_create_rejects_due_before_start() -> None:
    with pytest.raises(ValidationError):
        TaskCreate(title="X", start_date=date(2026, 11, 18), due_date=date(2026, 11, 17))


def test_create_rejects_too_many_checklist_items() -> None:
    with pytest.raises(ValidationError):
        TaskCreate(title="X", checklist=[ChecklistItemIn(title=f"mục {i}") for i in range(51)])


@pytest.mark.parametrize("field", ["title", "assignee_ids", "priority", "status", "labels"])
def test_update_rejects_explicit_null_for_required_fields(field: str) -> None:
    with pytest.raises(ValidationError):
        TaskUpdate(**{field: None})


def test_update_allows_clearing_optional_fields() -> None:
    update = TaskUpdate(description=None, department_id=None, start_date=None, due_date=None)
    assert update.model_dump(exclude_unset=True) == {
        "description": None,
        "department_id": None,
        "start_date": None,
        "due_date": None,
    }
