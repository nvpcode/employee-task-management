"""Dựng bộ lọc MongoDB cho danh sách đơn nghỉ. Hàm thuần để kiểm thử mà không cần DB."""

from datetime import date
from typing import Any

from bson import ObjectId


def build_leave_query(
    *,
    visible_employee_ids: list[ObjectId] | None,
    employee_id: ObjectId | None = None,
    status: str | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
) -> dict[str, Any] | None:
    """Ghép điều kiện lọc (AND); trả None nếu chắc chắn không có kết quả nào.

    Tham số:
        visible_employee_ids: danh sách nhân viên người gọi được phép xem; None nghĩa là không giới hạn (HR/ADMIN).
        employee_id: lọc theo một nhân viên; nếu nằm ngoài phạm vi được xem thì không có kết quả (trả None).
        from_date, to_date: chỉ lấy các đơn có khoảng ngày giao với khoảng này.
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

    if status is not None:
        query["status"] = status
    if from_date is not None:
        query["to_date"] = {"$gte": from_date.isoformat()}  # đơn kết thúc không trước `from_date`
    if to_date is not None:
        query["from_date"] = {"$lte": to_date.isoformat()}  # đơn bắt đầu không sau `to_date`
    return query
