"""Chuyển document MongoDB của ngày lễ sang schema trả ra API."""

from typing import Any

from app.features.holidays.schemas import HolidayOut


def to_holiday_out(doc: dict[str, Any]) -> HolidayOut:
    """Dựng `HolidayOut` từ document."""
    return HolidayOut(
        id=str(doc["_id"]),
        date=doc["date"],
        name=doc["name"],
        scope=doc["scope"],
        created_at=doc["created_at"],
    )
