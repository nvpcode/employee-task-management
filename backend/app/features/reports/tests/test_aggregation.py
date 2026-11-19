"""Test tổng hợp check-in, chọn dòng cần chú ý và đếm/gom nhóm task (`aggregation.py`, `mappers.py`)."""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.features.checkins.schemas import CheckinStatus
from app.features.reports.aggregation import (
    DayStatus,
    count_overdue,
    count_tasks,
    group_tasks,
    is_task_overdue,
    select_rows,
    summarize_days,
)
from app.features.reports.mappers import UNASSIGNED_DEPARTMENT_LABEL, to_group_rows

S = CheckinStatus
DEADLINE = datetime(2026, 11, 18, 2, 0, tzinfo=timezone.utc)


def day_status(code: str, day: str, status: CheckinStatus, *, overdue: bool = False) -> DayStatus:
    return DayStatus(
        business_date=day,
        employee={"_id": ObjectId(), "employee_code": code, "full_name": f"Người {code}"},
        status=status,
        exempt_reason=None,
        is_overdue=overdue,
        confirmed_at=None,
        deadline_at=DEADLINE,
    )


def task(status: str, due: str | None = None, department: ObjectId | None = None, assignees: list[ObjectId] | None = None) -> dict[str, Any]:
    return {"_id": ObjectId(), "status": status, "due_date": due, "department_id": department, "assignee_ids": assignees or []}


# --- Check-in ---


def test_summary_rate_is_on_time_over_required_excluding_exempt() -> None:
    items = [
        day_status("E1", "2026-11-18", S.ON_TIME),
        day_status("E2", "2026-11-18", S.LATE),
        day_status("E3", "2026-11-18", S.NOT_CHECKED_IN),
        day_status("E4", "2026-11-18", S.EXEMPT),
    ]
    summary, days = summarize_days(items)
    assert (summary.total, summary.required, summary.on_time) == (4, 3, 1)
    assert summary.on_time_rate == round(1 / 3, 4)
    assert len(days) == 1


def test_summary_rate_is_none_when_nobody_is_required() -> None:
    summary, _ = summarize_days([day_status("E1", "2026-11-18", S.EXEMPT)])
    assert summary.required == 0
    assert summary.on_time_rate is None


def test_summary_of_nothing_is_empty_not_an_error() -> None:
    summary, days = summarize_days([])
    assert (summary.total, summary.on_time_rate, days) == (0, None, [])


def test_per_day_summaries_are_grouped_and_ascending() -> None:
    items = [
        day_status("E1", "2026-11-18", S.LATE),
        day_status("E1", "2026-11-17", S.ON_TIME),
        day_status("E2", "2026-11-17", S.NOT_CHECKED_IN),
    ]
    summary, days = summarize_days(items)
    assert [day.business_date for day in days] == ["2026-11-17", "2026-11-18"]
    assert (days[0].summary.on_time, days[0].summary.not_checked_in) == (1, 1)
    assert days[1].summary.late == 1
    assert summary.total == 3  # lượt-ngày, không phải số người


def test_overdue_counts_only_unconfirmed_past_deadline() -> None:
    """Chưa xác nhận còn hạn không tính là quá hạn; trễ (đã xác nhận) cũng không tính vào đây."""
    items = [
        day_status("E1", "2026-11-17", S.NOT_CHECKED_IN, overdue=True),
        day_status("E2", "2026-11-18", S.NOT_CHECKED_IN, overdue=True),
        day_status("E3", "2026-11-18", S.NOT_CHECKED_IN, overdue=False),
        day_status("E4", "2026-11-18", S.LATE),
    ]
    assert count_overdue(items) == 2
    _, days = summarize_days(items)
    assert [(day.business_date, day.summary.not_checked_in, day.overdue_not_checked_in) for day in days] == [
        ("2026-11-17", 1, 1),
        ("2026-11-18", 2, 1),
    ]


def test_select_rows_defaults_to_not_checked_in_and_late_only() -> None:
    items = [
        day_status("E1", "2026-11-18", S.ON_TIME),
        day_status("E2", "2026-11-18", S.EXEMPT),
        day_status("E3", "2026-11-18", S.LATE),
        day_status("E4", "2026-11-18", S.NOT_CHECKED_IN),
    ]
    rows, total = select_rows(items, None, 10)
    assert total == 2
    assert {row.status for row in rows} == {S.LATE, S.NOT_CHECKED_IN}


def test_select_rows_with_status_filter_returns_that_status() -> None:
    items = [day_status("E1", "2026-11-18", S.ON_TIME), day_status("E2", "2026-11-18", S.LATE)]
    rows, total = select_rows(items, S.ON_TIME, 10)
    assert (total, [row.status for row in rows]) == (1, [S.ON_TIME])


def test_select_rows_orders_newest_day_first_then_overdue_first() -> None:
    items = [
        day_status("E1", "2026-11-17", S.NOT_CHECKED_IN),
        day_status("E2", "2026-11-18", S.LATE),
        day_status("E3", "2026-11-18", S.NOT_CHECKED_IN, overdue=True),
    ]
    rows, _ = select_rows(items, None, 10)
    assert [row.employee["employee_code"] for row in rows] == ["E3", "E2", "E1"]


def test_select_rows_truncates_but_reports_true_total() -> None:
    items = [day_status(f"E{i}", "2026-11-18", S.NOT_CHECKED_IN) for i in range(5)]
    rows, total = select_rows(items, None, 2)
    assert (len(rows), total) == (2, 5)


# --- Task ---


def test_overdue_requires_open_status_and_past_due_date() -> None:
    today = "2026-11-18"
    assert is_task_overdue(task("todo", "2026-11-17"), today)
    assert is_task_overdue(task("blocked", "2026-11-01"), today)
    assert not is_task_overdue(task("todo", "2026-11-18"), today)  # hạn là hôm nay: chưa quá hạn
    assert not is_task_overdue(task("done", "2026-11-01"), today)
    assert not is_task_overdue(task("cancelled", "2026-11-01"), today)
    assert not is_task_overdue(task("todo", None), today)


def test_count_tasks_by_status_and_overdue() -> None:
    tasks = [
        task("todo", "2026-11-10"),
        task("todo"),
        task("in_progress", "2026-11-30"),
        task("blocked", "2026-11-01"),
        task("done", "2026-11-01"),
        task("cancelled"),
    ]
    counts = count_tasks(tasks, "2026-11-18")
    assert (counts.todo, counts.in_progress, counts.blocked, counts.done, counts.cancelled) == (2, 1, 1, 1, 1)
    assert (counts.total, counts.overdue) == (6, 2)


def test_count_tasks_empty() -> None:
    counts = count_tasks([], "2026-11-18")
    assert counts.model_dump() == {
        "todo": 0, "in_progress": 0, "blocked": 0, "done": 0, "cancelled": 0, "total": 0, "overdue": 0,
    }


def test_group_by_department_with_unassigned_bucket() -> None:
    sales, tech = ObjectId(), ObjectId()
    tasks = [task("todo", department=sales), task("done", department=sales), task("todo", department=tech), task("todo")]
    grouped = group_tasks(tasks, lambda t: [t["department_id"]], "2026-11-18")
    assert grouped[sales].total == 2
    assert grouped[tech].total == 1
    assert grouped[None].total == 1

    rows = to_group_rows(grouped, {sales: "Kinh doanh", tech: "Kỹ thuật"}, missing_key_label=UNASSIGNED_DEPARTMENT_LABEL)
    assert rows[0].name == "Kinh doanh"  # nhiều việc nhất lên đầu khi không có việc quá hạn
    assert next(row for row in rows if row.key is None).name == UNASSIGNED_DEPARTMENT_LABEL


def test_group_by_assignee_counts_shared_task_for_each_person() -> None:
    a, b = ObjectId(), ObjectId()
    tasks = [task("todo", assignees=[a, b]), task("done", assignees=[a])]
    grouped = group_tasks(tasks, lambda t: list(t["assignee_ids"]), "2026-11-18")
    assert (grouped[a].total, grouped[b].total) == (2, 1)


def test_groups_with_overdue_tasks_sort_first() -> None:
    quiet, late = ObjectId(), ObjectId()
    tasks = [task("todo", assignees=[quiet]), task("todo", assignees=[quiet]), task("todo", "2026-11-01", assignees=[late])]
    grouped = group_tasks(tasks, lambda t: list(t["assignee_ids"]), "2026-11-18")
    rows = to_group_rows(grouped, {quiet: "An", late: "Bình"}, missing_key_label="?")
    assert [row.name for row in rows] == ["Bình", "An"]
