"""Test phạm vi quyền trong bộ lọc báo cáo (`queries.py`): TC14, không rò dữ liệu ngoài phạm vi."""

from datetime import date

from bson import ObjectId

from app.features.reports.queries import build_report_employee_query, build_task_report_query


def test_employee_query_company_wide_for_hr_only_active() -> None:
    assert build_report_employee_query(visible_employee_ids=None) == {"status": "active"}


def test_employee_query_manager_limited_to_visible() -> None:
    me, report = ObjectId(), ObjectId()
    query = build_report_employee_query(visible_employee_ids=[me, report])
    assert query == {"status": "active", "_id": {"$in": [me, report]}}


def test_employee_query_manager_filtering_outsider_is_empty() -> None:
    assert build_report_employee_query(visible_employee_ids=[ObjectId()], employee_id=ObjectId()) is None


def test_employee_query_manager_filtering_visible_employee() -> None:
    me, report = ObjectId(), ObjectId()
    query = build_report_employee_query(visible_employee_ids=[me, report], employee_id=report)
    assert query is not None and query["_id"] == report


def test_employee_query_other_manager_filter_cannot_widen_scope() -> None:
    """Quản lý lọc theo `manager_id` của người khác: điều kiện phạm vi vẫn còn nên không thấy thêm ai."""
    me, other_manager = ObjectId(), ObjectId()
    query = build_report_employee_query(visible_employee_ids=[me], manager_id=other_manager)
    assert query is not None
    assert query["manager_id"] == other_manager
    assert query["_id"] == {"$in": [me]}


def test_task_query_unrestricted_and_empty_for_hr_without_filters() -> None:
    assert build_task_report_query(visible_employee_ids=None) == {}


def test_task_query_manager_scoped_by_assignees() -> None:
    me, report = ObjectId(), ObjectId()
    assert build_task_report_query(visible_employee_ids=[me, report]) == {
        "$and": [{"assignee_ids": {"$in": [me, report]}}]
    }


def test_task_query_assignee_outside_scope_is_none() -> None:
    assert build_task_report_query(visible_employee_ids=[ObjectId()], assignee_id=ObjectId()) is None


def test_task_query_combines_filters_with_and() -> None:
    department = ObjectId()
    query = build_task_report_query(
        visible_employee_ids=None,
        department_id=department,
        status="blocked",
        due_from=date(2026, 11, 1),
        due_to=date(2026, 11, 30),
    )
    assert query == {
        "$and": [
            {"department_id": department},
            {"status": "blocked"},
            {"due_date": {"$gte": "2026-11-01", "$lte": "2026-11-30"}},
        ]
    }
