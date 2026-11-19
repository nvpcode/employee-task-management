"""Dựng bộ lọc MongoDB cho nhật ký gửi và gộp số đếm. Hàm thuần để kiểm thử mà không cần DB."""

from collections.abc import Mapping
from datetime import date
from typing import Any

from bson import ObjectId

from app.features.notifications.admin_schemas import NotificationSummaryOut, StatusFilter
from app.features.notifications.schemas import LogStatus

WAITING_STATUSES = (LogStatus.PENDING.value, LogStatus.SENDING.value, LogStatus.RETRYING.value)


def _involves(who: list[ObjectId] | ObjectId) -> dict[str, Any]:
    """Điều kiện "người nhận hoặc người được nhắc tới nằm trong tập (hoặc là người này)"."""
    if isinstance(who, list):
        return {"$or": [{"recipient_id": {"$in": who}}, {"employee_ids": {"$in": who}}]}
    return {"$or": [{"recipient_id": who}, {"employee_ids": who}]}


def build_log_query(
    *,
    visible_employee_ids: list[ObjectId] | None,
    employee_id: ObjectId | None = None,
    status: StatusFilter | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
) -> dict[str, Any] | None:
    """Ghép điều kiện lọc (AND); trả None nếu chắc chắn không có kết quả (lọc nhân viên ngoài phạm vi).

    Vì sao tính cả `employee_ids` chứ không chỉ `recipient_id`: thư tổng hợp gửi cho quản lý liệt kê nhân viên của họ, và quản lý
    cần thấy ai bị nhắc; còn thư nhắc gửi cho chính nhân viên thì người nhận đã nằm trong phạm vi.
    """
    clauses: list[dict[str, Any]] = []
    if visible_employee_ids is not None:
        if employee_id is not None and employee_id not in visible_employee_ids:
            return None
        clauses.append(_involves(visible_employee_ids))
    if employee_id is not None:
        clauses.append(_involves(employee_id))

    if status == StatusFilter.WAITING:
        clauses.append({"status": {"$in": list(WAITING_STATUSES)}})
    elif status is not None:
        clauses.append({"status": status.value})

    business_date: dict[str, str] = {}
    if from_date is not None:
        business_date["$gte"] = from_date.isoformat()
    if to_date is not None:
        business_date["$lte"] = to_date.isoformat()
    if business_date:
        clauses.append({"business_date": business_date})

    if not clauses:
        return {}
    return clauses[0] if len(clauses) == 1 else {"$and": clauses}


def summarize(counts: Mapping[str, int]) -> NotificationSummaryOut:
    """Gộp số đếm theo từng trạng thái thật thành các nhóm hiển thị."""
    failed = counts.get(LogStatus.FAILED.value, 0)
    return NotificationSummaryOut(
        total=sum(counts.values()),
        sent=counts.get(LogStatus.SENT.value, 0),
        failed=failed,
        cancelled=counts.get(LogStatus.CANCELLED.value, 0),
        waiting=sum(counts.get(status, 0) for status in WAITING_STATUSES),
        needs_manual=failed,
    )
