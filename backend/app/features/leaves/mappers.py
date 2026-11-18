"""Chuyển document MongoDB của đơn nghỉ sang schema trả ra API."""

from collections.abc import Mapping
from typing import Any

from bson import ObjectId

from app.features.leaves.policy import is_past
from app.features.leaves.schemas import LeaveOut
from app.shared.object_id import to_str_id


def to_leave_out(doc: dict[str, Any], names: Mapping[ObjectId, str], today_iso: str) -> LeaveOut:
    """Dựng `LeaveOut` từ document.

    `names` là `{employee_id: họ tên}` đã tra trước cho chủ đơn, người duyệt và người hủy (một truy vấn cho cả trang);
    `today_iso` là ngày nghiệp vụ hôm nay, dùng để tính `is_past`.
    """
    decided_by = doc.get("decided_by")
    cancelled_by = doc.get("cancelled_by")
    return LeaveOut(
        id=str(doc["_id"]),
        employee_id=str(doc["employee_id"]),
        employee_name=names.get(doc["employee_id"]),
        from_date=doc["from_date"],
        to_date=doc["to_date"],
        day_part=doc["day_part"],
        type=doc["type"],
        reason=doc.get("reason"),
        status=doc["status"],
        decided_by=to_str_id(decided_by),
        decided_by_name=names.get(decided_by) if decided_by else None,
        decided_at=doc.get("decided_at"),
        decision_note=doc.get("decision_note"),
        cancelled_by_name=names.get(cancelled_by) if cancelled_by else None,
        cancelled_at=doc.get("cancelled_at"),
        cancel_note=doc.get("cancel_note"),
        is_past=is_past(doc["to_date"], today_iso),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
