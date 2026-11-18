"""Test chính sách nghỉ phép thuần: xin bù ngày đã qua, đếm ngày làm việc, quy tắc hủy đơn."""

from datetime import date

import pytest

from app.features.leaves.policy import (
    SKIP_HOLIDAY,
    SKIP_NOT_WORKING_DAY,
    cancel_requires_note,
    check_start_date,
    is_past,
    owner_may_cancel,
    working_days_in_range,
)
from app.features.leaves.schemas import LeaveType

TODAY = date(2026, 11, 18)  # Thứ Tư
MON_FRI = {1, 2, 3, 4, 5}


def start_problem(leave_type: LeaveType, from_date: date, can_backdate: bool = False) -> str | None:
    return check_start_date(
        leave_type=leave_type, from_date=from_date, today=TODAY, sick_backdate_days=3, can_backdate=can_backdate
    )


def test_annual_leave_cannot_start_in_the_past() -> None:
    assert start_problem(LeaveType.ANNUAL, date(2026, 11, 17)) is not None
    assert start_problem(LeaveType.ANNUAL, TODAY) is None
    assert start_problem(LeaveType.ANNUAL, date(2026, 12, 1)) is None


def test_sick_leave_can_be_backdated_by_a_few_days_only() -> None:
    assert start_problem(LeaveType.SICK, date(2026, 11, 15)) is None  # đúng 3 ngày trước
    assert start_problem(LeaveType.SICK, date(2026, 11, 14)) is not None  # 4 ngày trước


@pytest.mark.parametrize("leave_type", list(LeaveType))
def test_hr_may_backdate_any_type(leave_type: LeaveType) -> None:
    assert start_problem(leave_type, date(2026, 1, 5), can_backdate=True) is None


def test_working_days_skip_weekend_and_holiday() -> None:
    # Thứ Năm 19/11 → Thứ Ba 24/11: T5, T6 làm việc; T7, CN nghỉ; T2 là ngày lễ; T3 làm việc.
    result = working_days_in_range(date(2026, 11, 19), date(2026, 11, 24), MON_FRI, {"2026-11-23"})
    assert result.count == 3
    assert result.skipped == [
        ("2026-11-21", SKIP_NOT_WORKING_DAY),
        ("2026-11-22", SKIP_NOT_WORKING_DAY),
        ("2026-11-23", SKIP_HOLIDAY),
    ]


def test_weekend_only_range_has_no_working_day() -> None:
    assert working_days_in_range(date(2026, 11, 21), date(2026, 11, 22), MON_FRI, set()).count == 0


def test_single_working_day_counts_one() -> None:
    assert working_days_in_range(TODAY, TODAY, MON_FRI, set()).count == 1


def test_custom_schedule_counts_saturday() -> None:
    mon_sat = {1, 2, 3, 4, 5, 6}
    assert working_days_in_range(date(2026, 11, 21), date(2026, 11, 21), mon_sat, set()).count == 1


def test_is_past_only_when_whole_range_before_today() -> None:
    assert is_past("2026-11-17", "2026-11-18")
    assert not is_past("2026-11-18", "2026-11-18")


def test_owner_cancels_pending_anytime_and_approved_only_before_start() -> None:
    assert owner_may_cancel("pending", "2026-11-10", "2026-11-18")
    assert owner_may_cancel("approved", "2026-11-19", "2026-11-18")
    assert not owner_may_cancel("approved", "2026-11-18", "2026-11-18")  # đã tới ngày nghỉ
    assert not owner_may_cancel("approved", "2026-11-10", "2026-11-18")
    assert not owner_may_cancel("rejected", "2026-11-30", "2026-11-18")


def test_hr_needs_a_note_only_when_cancelling_started_approved_leave() -> None:
    assert cancel_requires_note("approved", "2026-11-18", "2026-11-18")
    assert not cancel_requires_note("approved", "2026-11-19", "2026-11-18")
    assert not cancel_requires_note("pending", "2026-11-10", "2026-11-18")
