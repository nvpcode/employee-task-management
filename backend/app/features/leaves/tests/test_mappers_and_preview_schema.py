"""Test mapper đơn nghỉ (tên người duyệt/hủy, `is_past`) và kiểm tra schema xem trước số ngày."""

from datetime import date, datetime, timezone

import pytest
from bson import ObjectId
from pydantic import ValidationError

from app.features.leaves.mappers import to_leave_out
from app.features.leaves.schemas import LeaveCreate, LeavePreviewQuery

NOW = datetime(2026, 11, 18, tzinfo=timezone.utc)


def doc(**overrides: object) -> dict:
    base = {
        "_id": ObjectId(),
        "employee_id": ObjectId(),
        "from_date": "2026-11-16",
        "to_date": "2026-11-17",
        "day_part": "full",
        "type": "annual",
        "status": "pending",
        "created_at": NOW,
        "updated_at": NOW,
    }
    return {**base, **overrides}


def test_mapper_resolves_owner_decider_and_canceller_names() -> None:
    owner, boss, hr = ObjectId(), ObjectId(), ObjectId()
    leave = doc(employee_id=owner, decided_by=boss, cancelled_by=hr, cancel_note="Nhầm ngày")
    out = to_leave_out(leave, {owner: "Lan", boss: "Quản lý", hr: "Nhân sự"}, "2026-11-18")
    assert (out.employee_name, out.decided_by_name, out.cancelled_by_name) == ("Lan", "Quản lý", "Nhân sự")
    assert out.cancel_note == "Nhầm ngày"


def test_mapper_marks_fully_past_leave() -> None:
    assert to_leave_out(doc(), {}, "2026-11-18").is_past is True  # kết thúc 17/11
    assert to_leave_out(doc(to_date="2026-11-18"), {}, "2026-11-18").is_past is False


def test_mapper_leaves_names_empty_when_nobody_decided() -> None:
    out = to_leave_out(doc(), {}, "2026-11-18")
    assert out.decided_by_name is None and out.cancelled_by_name is None


def test_preview_query_rejects_reversed_range() -> None:
    with pytest.raises(ValidationError):
        LeavePreviewQuery(from_date=date(2026, 11, 18), to_date=date(2026, 11, 17))


def test_create_and_preview_reject_absurdly_long_range() -> None:
    with pytest.raises(ValidationError):
        LeaveCreate(from_date=date(2026, 1, 1), to_date=date(2027, 12, 31))
    with pytest.raises(ValidationError):
        LeavePreviewQuery(from_date=date(2026, 1, 1), to_date=date(2027, 12, 31))
