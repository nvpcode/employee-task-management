"""Tính toán thuần của báo cáo: tổng hợp check-in theo ngày, chọn dòng cần chú ý, đếm và gom nhóm task.

Không I/O và không phụ thuộc DB nên test trực tiếp bằng dữ liệu dựng tay. Trạng thái check-in ở đây đã được suy ra bởi
`features/checkins/rules.resolve_status` (nguồn sự thật duy nhất), file này KHÔNG tự suy ra lại.
"""

from collections.abc import Callable, Hashable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from app.features.checkins.mappers import summarize
from app.features.checkins.queries import sort_key
from app.features.checkins.schemas import CheckinStatus, ExemptReason, StatusSummary
from app.features.reports.schemas import DaySummary, TaskCounts
from app.features.tasks.schemas import OPEN_STATUSES, TaskStatus

_OPEN_VALUES = frozenset(status.value for status in OPEN_STATUSES)
_PROBLEM_STATUSES = (CheckinStatus.NOT_CHECKED_IN, CheckinStatus.LATE)  # mặc định danh sách chỉ liệt kê hai nhóm này


@dataclass(frozen=True)
class DayStatus:
    """Trạng thái của một nhân viên trong một ngày, rút gọn từ kết quả của `StatusResolver`."""

    business_date: str
    employee: dict[str, Any]
    status: CheckinStatus
    exempt_reason: ExemptReason | None
    is_overdue: bool
    confirmed_at: datetime | None
    deadline_at: datetime


def summarize_days(items: list[DayStatus]) -> tuple[StatusSummary, list[DaySummary]]:
    """Tổng hợp toàn khoảng (theo lượt-ngày) và từng ngày (tăng dần theo ngày).

    Tỷ lệ đúng giờ = on_time / required, `exempt` không vào mẫu số, `None` khi không ai có nghĩa vụ (docs/spec.md §10.1);
    việc tính nằm ở `checkins.mappers.summarize` để dashboard và màn "Nhóm hôm nay" không bao giờ lệch nhau.
    """
    by_day: dict[str, list[DayStatus]] = {}
    for item in items:
        by_day.setdefault(item.business_date, []).append(item)
    days = [
        DaySummary(
            business_date=day,
            summary=summarize([entry.status for entry in entries]),
            overdue_not_checked_in=count_overdue(entries),
        )
        for day, entries in sorted(by_day.items())
    ]
    return summarize([item.status for item in items]), days


def count_overdue(items: list[DayStatus]) -> int:
    """Số lượt-ngày chưa xác nhận VÀ đã quá hạn (theo cờ `is_overdue` do `resolve_status` tính, không tự suy lại)."""
    return sum(1 for item in items if item.status == CheckinStatus.NOT_CHECKED_IN and item.is_overdue)


def select_rows(
    items: list[DayStatus], status: CheckinStatus | None, limit: int
) -> tuple[list[DayStatus], int]:
    """Chọn các dòng hiển thị: mặc định chỉ người chưa xác nhận và xác nhận trễ; có `status` thì đúng trạng thái đó.

    Thứ tự: ngày mới nhất trước; trong một ngày, người chưa xác nhận đã quá hạn lên đầu (cùng `sort_key` với màn nhóm).
    Trả `(các dòng đã cắt theo limit, tổng số dòng khớp)` để giao diện báo "còn nữa".
    """
    wanted = (status,) if status is not None else _PROBLEM_STATUSES
    rows = [item for item in items if item.status in wanted]
    rows.sort(key=lambda item: sort_key(item.status, item.is_overdue, item.employee["employee_code"]))
    rows.sort(key=lambda item: item.business_date, reverse=True)  # sắp ổn định: giữ thứ tự `sort_key` trong cùng ngày
    return rows[:limit], len(rows)


def is_task_overdue(task: dict[str, Any], today_iso: str) -> bool:
    """Quá hạn = còn phải làm (todo/in_progress/blocked), có hạn và hạn đã qua (khớp `build_task_query(overdue=True)`)."""
    due_date = task.get("due_date")
    return task["status"] in _OPEN_VALUES and due_date is not None and due_date < today_iso


def count_tasks(tasks: list[dict[str, Any]], today_iso: str) -> TaskCounts:
    """Đếm task theo trạng thái cộng số quá hạn. Trạng thái lạ chỉ tính vào `total`, không làm hỏng báo cáo."""
    counts = TaskCounts(total=len(tasks))
    known = {status.value for status in TaskStatus}
    for task in tasks:
        if task["status"] in known:
            setattr(counts, task["status"], getattr(counts, task["status"]) + 1)
        if is_task_overdue(task, today_iso):
            counts.overdue += 1
    return counts


def group_tasks(
    tasks: list[dict[str, Any]],
    keys_of: Callable[[dict[str, Any]], list[Hashable]],
    today_iso: str,
) -> dict[Hashable, TaskCounts]:
    """Gom task theo khóa rồi đếm. Một task có thể thuộc nhiều nhóm (nhiều người phụ trách) nên tổng các nhóm có thể lớn hơn tổng task."""
    grouped: dict[Hashable, list[dict[str, Any]]] = {}
    for task in tasks:
        for key in keys_of(task):
            grouped.setdefault(key, []).append(task)
    return {key: count_tasks(group, today_iso) for key, group in grouped.items()}


def sort_group_rows[T](rows: list[tuple[T, str, TaskCounts]]) -> list[tuple[T, str, TaskCounts]]:
    """Nhóm nhiều việc quá hạn lên đầu, rồi nhiều việc nhất, rồi theo tên để thứ tự ổn định giữa các lần tải."""
    return sorted(rows, key=lambda row: (-row[2].overdue, -row[2].total, row[1].lower()))
