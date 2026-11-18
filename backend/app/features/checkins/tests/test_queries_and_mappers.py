"""Test bộ lọc lịch sử, sắp thứ tự, tổng hợp và snapshot (`queries.py`, `mappers.py`): TC11, TC18 trong docs/spec.md §13.1."""

from datetime import date

import pytest
from bson import ObjectId

from app.features.checkins.mappers import build_task_snapshot, summarize
from app.features.checkins.queries import build_history_query, sort_key
from app.features.checkins.schemas import CheckinStatus

S = CheckinStatus


def test_history_query_unrestricted_for_hr() -> None:
    assert build_history_query(visible_employee_ids=None) == {}


def test_history_query_limits_to_visible_employees() -> None:
    mine, teammate = ObjectId(), ObjectId()
    assert build_history_query(visible_employee_ids=[mine, teammate]) == {"employee_id": {"$in": [mine, teammate]}}


def test_history_query_outside_scope_returns_none() -> None:
    """TC14: lọc theo nhân viên ngoài phạm vi quyền thì không có kết quả, không lộ dữ liệu."""
    assert build_history_query(visible_employee_ids=[ObjectId()], employee_id=ObjectId()) is None


def test_history_query_date_range_is_inclusive() -> None:
    query = build_history_query(visible_employee_ids=None, from_date=date(2026, 11, 1), to_date=date(2026, 11, 30))
    assert query == {"business_date": {"$gte": "2026-11-01", "$lte": "2026-11-30"}}


def test_sort_puts_overdue_unconfirmed_first_and_exempt_last() -> None:
    rows = [
        (S.EXEMPT, False, "E1"),
        (S.ON_TIME, False, "E2"),
        (S.NOT_CHECKED_IN, False, "E3"),  # chưa xác nhận, còn hạn
        (S.LATE, False, "E4"),
        (S.NOT_CHECKED_IN, True, "E5"),  # chưa xác nhận, đã quá hạn
    ]
    ordered = [code for _, _, code in sorted(rows, key=lambda row: sort_key(*row))]
    assert ordered == ["E5", "E3", "E4", "E2", "E1"]


def test_summary_rate_excludes_exempt_from_denominator() -> None:
    """Tỷ lệ đúng giờ = on_time / required, `exempt` không tính vào mẫu số (docs/spec.md §10.1)."""
    summary = summarize([S.ON_TIME, S.ON_TIME, S.LATE, S.NOT_CHECKED_IN, S.EXEMPT, S.EXEMPT])
    assert (summary.total, summary.exempt, summary.required) == (6, 2, 4)
    assert (summary.on_time, summary.late, summary.not_checked_in) == (2, 1, 1)
    assert summary.on_time_rate == 0.5


def test_summary_rate_is_none_when_nobody_is_required() -> None:
    assert summarize([S.EXEMPT, S.EXEMPT]).on_time_rate is None
    assert summarize([]).on_time_rate is None


def test_snapshot_copies_task_state_at_confirmation_time() -> None:
    task = {
        "_id": ObjectId(),
        "title": "Kiểm tra tiến độ dự án",
        "status": "in_progress",
        "priority": "high",
        "due_date": "2026-11-20",
        "checklist_items": [{"id": "a", "title": "Gọi khách", "done": True}, {"id": "b", "title": "Gửi báo giá", "done": False}],
    }
    snapshot = build_task_snapshot([task])
    assert snapshot == [
        {
            "task_id": task["_id"],
            "title": "Kiểm tra tiến độ dự án",
            "status": "in_progress",
            "priority": "high",
            "due_date": "2026-11-20",
            "checklist": [{"title": "Gọi khách", "done": True}, {"title": "Gửi báo giá", "done": False}],
        }
    ]
    # Sửa task sau đó không làm đổi snapshot đã chụp (bản sao độc lập).
    task["title"] = "Đã đổi tên"
    task["checklist_items"][0]["done"] = False
    assert snapshot[0]["title"] == "Kiểm tra tiến độ dự án"
    assert snapshot[0]["checklist"][0]["done"] is True


@pytest.mark.parametrize("tasks", [[]])
def test_snapshot_of_no_tasks_is_empty(tasks: list) -> None:
    assert build_task_snapshot(tasks) == []
