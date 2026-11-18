"""Chuyển document MongoDB của lịch làm việc sang schema trả ra API."""

from typing import Any

from app.features.schedules.schemas import ScheduleOut


def to_schedule_out(doc: dict[str, Any]) -> ScheduleOut:
    """Dựng `ScheduleOut` từ document."""
    return ScheduleOut(
        id=str(doc["_id"]),
        name=doc["name"],
        weekdays=doc["weekdays"],
        timezone=doc["timezone"],
        checkin_deadline=doc["checkin_deadline"],
        is_active=doc["is_active"],
        is_default=doc["is_default"],
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
