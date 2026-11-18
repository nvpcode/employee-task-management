"""Dựng bộ lọc MongoDB cho lịch sử xác nhận và sắp thứ tự danh sách trạng thái. Hàm thuần, test không cần DB."""

from datetime import date
from typing import Any

from bson import ObjectId

from app.features.checkins.schemas import CheckinStatus

# Thứ tự hiển thị danh sách trạng thái cả nhóm: người cần để ý lên đầu.
STATUS_ORDER = {
    CheckinStatus.NOT_CHECKED_IN: 0,
    CheckinStatus.LATE: 1,
    CheckinStatus.ON_TIME: 2,
    CheckinStatus.EXEMPT: 3,
}


def build_history_query(
    *,
    visible_employee_ids: list[ObjectId] | None,
    employee_id: ObjectId | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
) -> dict[str, Any] | None:
    """Ghép điều kiện lọc lịch sử (AND); trả None nếu chắc chắn không có kết quả (lọc người ngoài phạm vi được xem).

    Tham số:
        visible_employee_ids: nhân viên người gọi được xem; None nghĩa là không giới hạn (HR/ADMIN).
    """
    query: dict[str, Any] = {}
    if visible_employee_ids is not None:
        if employee_id is not None:
            if employee_id not in visible_employee_ids:
                return None
            query["employee_id"] = employee_id
        else:
            query["employee_id"] = {"$in": visible_employee_ids}
    elif employee_id is not None:
        query["employee_id"] = employee_id

    date_range: dict[str, str] = {}
    if from_date is not None:
        date_range["$gte"] = from_date.isoformat()
    if to_date is not None:
        date_range["$lte"] = to_date.isoformat()
    if date_range:
        query["business_date"] = date_range
    return query


def sort_key(status: CheckinStatus, is_overdue: bool, employee_code: str) -> tuple[int, int, str]:
    """Khóa sắp xếp: theo thứ tự trạng thái, trong nhóm chưa xác nhận thì người đã quá hạn lên trước, rồi theo mã nhân viên."""
    return (STATUS_ORDER[status], 0 if is_overdue else 1, employee_code)
