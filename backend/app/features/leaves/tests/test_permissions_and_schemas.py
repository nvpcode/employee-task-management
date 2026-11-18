"""Test phân quyền nghỉ phép, dựng bộ lọc và kiểm tra schema đơn nghỉ."""

from datetime import date

import pytest
from bson import ObjectId
from pydantic import ValidationError

from app.core.roles import Role
from app.features.leaves.permissions import can_cancel_leave, can_decide_leave, can_view_leave
from app.features.leaves.queries import build_leave_query
from app.features.leaves.schemas import DayPart, LeaveCreate

OWNER, MANAGER_ID, OTHER = "owner-id", "manager-id", "other-id"


def test_hr_and_admin_decide_anyone_but_themselves() -> None:
    assert can_decide_leave(Role.HR, "hr-id", OWNER, MANAGER_ID)
    assert can_decide_leave(Role.ADMIN, "admin-id", OWNER, None)
    assert not can_decide_leave(Role.HR, "hr-id", "hr-id", None)  # không tự duyệt đơn của mình
    assert not can_decide_leave(Role.ADMIN, "admin-id", "admin-id", None)


def test_manager_decides_only_direct_reports() -> None:
    assert can_decide_leave(Role.MANAGER, MANAGER_ID, OWNER, MANAGER_ID)
    assert not can_decide_leave(Role.MANAGER, MANAGER_ID, OWNER, OTHER)  # nhân viên của quản lý khác
    assert not can_decide_leave(Role.MANAGER, MANAGER_ID, OWNER, None)
    assert not can_decide_leave(Role.MANAGER, MANAGER_ID, MANAGER_ID, None)  # đơn của chính quản lý


def test_employee_cannot_decide() -> None:
    assert not can_decide_leave(Role.EMPLOYEE, OWNER, OTHER, OWNER)


def test_view_scope() -> None:
    assert can_view_leave(Role.EMPLOYEE, OWNER, OWNER, None)
    assert not can_view_leave(Role.EMPLOYEE, OTHER, OWNER, None)
    assert can_view_leave(Role.MANAGER, MANAGER_ID, OWNER, MANAGER_ID)
    assert not can_view_leave(Role.MANAGER, MANAGER_ID, OWNER, OTHER)
    assert can_view_leave(Role.HR, "hr-id", OWNER, None)


def test_cancel_by_owner_or_hr_only() -> None:
    assert can_cancel_leave(Role.EMPLOYEE, OWNER, OWNER)
    assert can_cancel_leave(Role.HR, "hr-id", OWNER)
    assert not can_cancel_leave(Role.MANAGER, MANAGER_ID, OWNER)
    assert not can_cancel_leave(Role.EMPLOYEE, OTHER, OWNER)


def test_query_unrestricted_for_hr() -> None:
    assert build_leave_query(visible_employee_ids=None) == {}


def test_query_limits_to_visible_employees() -> None:
    mine, teammate = ObjectId(), ObjectId()
    assert build_leave_query(visible_employee_ids=[mine, teammate]) == {"employee_id": {"$in": [mine, teammate]}}


def test_query_returns_none_when_filtering_outside_scope() -> None:
    assert build_leave_query(visible_employee_ids=[ObjectId()], employee_id=ObjectId()) is None


def test_query_overlap_filters_use_iso_dates() -> None:
    query = build_leave_query(visible_employee_ids=None, from_date=date(2026, 11, 1), to_date=date(2026, 11, 30), status="approved")
    assert query == {"status": "approved", "to_date": {"$gte": "2026-11-01"}, "from_date": {"$lte": "2026-11-30"}}


def test_create_accepts_single_half_day() -> None:
    leave = LeaveCreate(from_date=date(2026, 11, 17), to_date=date(2026, 11, 17), day_part=DayPart.MORNING)
    assert leave.day_part == DayPart.MORNING


def test_create_rejects_half_day_over_multiple_days() -> None:
    with pytest.raises(ValidationError):
        LeaveCreate(from_date=date(2026, 11, 17), to_date=date(2026, 11, 18), day_part=DayPart.AFTERNOON)


def test_create_rejects_end_before_start() -> None:
    with pytest.raises(ValidationError):
        LeaveCreate(from_date=date(2026, 11, 18), to_date=date(2026, 11, 17))
