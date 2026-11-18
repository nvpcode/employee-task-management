"""Test chọn lịch hiệu lực (`effective.py`) và kiểm tra schema lịch (`schemas.py`)."""

from datetime import time

import pytest
from bson import ObjectId
from pydantic import ValidationError

from app.core.config import Settings
from app.features.schedules.effective import EffectiveSchedule, pick_schedule
from app.features.schedules.schemas import ScheduleCreate, ScheduleUpdate

SETTINGS = Settings(jwt_secret="x" * 32)
DEFAULT = EffectiveSchedule.from_settings(SETTINGS)


def schedule_doc(*, active: bool = True, deadline: str = "08:30", weekdays: list[int] | None = None) -> dict:
    return {
        "_id": ObjectId(),
        "timezone": "Asia/Ho_Chi_Minh",
        "weekdays": weekdays or [1, 2, 3, 4, 5, 6],
        "checkin_deadline": deadline,
        "is_active": active,
    }


def test_settings_fallback_is_monday_to_friday_at_nine() -> None:
    assert DEFAULT.weekdays == frozenset({1, 2, 3, 4, 5})
    assert DEFAULT.deadline == time(9, 0)
    assert DEFAULT.timezone == "Asia/Ho_Chi_Minh"
    assert DEFAULT.schedule_id is None


def test_employee_without_own_schedule_uses_default() -> None:
    assert pick_schedule({"_id": ObjectId()}, {}, DEFAULT) is DEFAULT


def test_employee_with_active_own_schedule_uses_it() -> None:
    own = schedule_doc(deadline="08:30")
    employee = {"_id": ObjectId(), "schedule_id": own["_id"]}
    picked = pick_schedule(employee, {own["_id"]: own}, DEFAULT)
    assert picked.deadline == time(8, 30)
    assert picked.weekdays == frozenset({1, 2, 3, 4, 5, 6})


def test_inactive_own_schedule_falls_back_to_default() -> None:
    own = schedule_doc(active=False)
    employee = {"_id": ObjectId(), "schedule_id": own["_id"]}
    assert pick_schedule(employee, {own["_id"]: own}, DEFAULT) is DEFAULT


def test_dangling_schedule_reference_falls_back_to_default() -> None:
    employee = {"_id": ObjectId(), "schedule_id": ObjectId()}
    assert pick_schedule(employee, {}, DEFAULT) is DEFAULT


def test_create_normalizes_weekdays_and_deadline() -> None:
    data = ScheduleCreate(name="Hành chính", weekdays=[5, 1, 1, 3], checkin_deadline="09:05")
    assert data.weekdays == [1, 3, 5]
    assert data.checkin_deadline == "09:05"


@pytest.mark.parametrize(
    "overrides",
    [{"weekdays": []}, {"weekdays": [0]}, {"weekdays": [8]}, {"checkin_deadline": "9h"}, {"timezone": "Mars/Olympus"}],
)
def test_create_rejects_invalid_values(overrides: dict) -> None:
    payload = {"name": "Lỗi", "weekdays": [1, 2], **overrides}
    with pytest.raises(ValidationError):
        ScheduleCreate(**payload)


@pytest.mark.parametrize("field", ["name", "weekdays", "timezone", "checkin_deadline", "is_active", "is_default"])
def test_update_rejects_explicit_null(field: str) -> None:
    with pytest.raises(ValidationError):
        ScheduleUpdate(**{field: None})
