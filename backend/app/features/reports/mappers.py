"""Chuyển kết quả suy ra/tổng hợp sang schema trả ra API của báo cáo."""

from collections.abc import Hashable
from typing import Any

from bson import ObjectId

from app.features.checkins.status_resolver import ResolvedStatus
from app.features.reports.aggregation import DayStatus, sort_group_rows
from app.features.reports.schemas import CheckinRow, TaskCounts, TaskGroupRow
from app.shared.object_id import to_str_id

UNASSIGNED_DEPARTMENT_LABEL = "Chưa gán phòng ban"
UNKNOWN_NAME_LABEL = "(không rõ)"  # id còn trong task nhưng hồ sơ/phòng ban không đọc được


def to_day_status(resolved: ResolvedStatus) -> DayStatus:
    """Rút gọn `ResolvedStatus` thành dữ liệu báo cáo cần dùng."""
    resolution = resolved.resolution
    return DayStatus(
        business_date=resolved.business_date,
        employee=resolved.employee,
        status=resolution.status,
        exempt_reason=resolution.exempt_reason,
        is_overdue=resolution.is_overdue,
        confirmed_at=resolved.checkin["confirmed_at"] if resolved.checkin else None,
        deadline_at=resolved.deadline_at,
    )


def to_checkin_row(item: DayStatus, department_names: dict[ObjectId, str]) -> CheckinRow:
    """Dựng một dòng báo cáo kèm tên phòng ban."""
    department_id = item.employee.get("department_id")
    return CheckinRow(
        employee_id=str(item.employee["_id"]),
        employee_code=item.employee["employee_code"],
        full_name=item.employee["full_name"],
        department_id=to_str_id(department_id),
        department_name=department_names.get(department_id) if department_id is not None else None,
        business_date=item.business_date,
        status=item.status,
        exempt_reason=item.exempt_reason,
        is_overdue=item.is_overdue,
        confirmed_at=item.confirmed_at,
        deadline_at=item.deadline_at,
    )


def to_group_rows(
    counts_by_key: dict[Hashable, TaskCounts], names: dict[Any, str], *, missing_key_label: str
) -> list[TaskGroupRow]:
    """Dựng danh sách nhóm đã sắp thứ tự; khóa `None` mang nhãn `missing_key_label`, khóa không có tên dùng nhãn chung."""
    rows = [
        (
            key,
            missing_key_label if key is None else names.get(key, UNKNOWN_NAME_LABEL),
            counts,
        )
        for key, counts in counts_by_key.items()
    ]
    return [
        TaskGroupRow(key=None if key is None else str(key), name=name, counts=counts)
        for key, name, counts in sort_group_rows(rows)
    ]
