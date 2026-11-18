"""Chuyển document MongoDB của đơn nghỉ sang schema trả ra API."""

from typing import Any

from app.features.leaves.schemas import LeaveOut
from app.shared.object_id import to_str_id


def to_leave_out(doc: dict[str, Any], employee_name: str | None) -> LeaveOut:
    """Dựng `LeaveOut` từ document và tên nhân viên đã tra trước."""
    return LeaveOut(
        id=str(doc["_id"]),
        employee_id=str(doc["employee_id"]),
        employee_name=employee_name,
        from_date=doc["from_date"],
        to_date=doc["to_date"],
        day_part=doc["day_part"],
        type=doc["type"],
        reason=doc.get("reason"),
        status=doc["status"],
        decided_by=to_str_id(doc.get("decided_by")),
        decided_at=doc.get("decided_at"),
        decision_note=doc.get("decision_note"),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
