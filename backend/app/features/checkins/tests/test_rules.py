"""Test suy ra trạng thái check-in (`rules.py`): các kịch bản TC01-TC06, TC13, TC16, TC17 trong docs/spec.md §13.1."""

from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo

from app.core.business_time import deadline_at_utc
from app.features.checkins.rules import StatusInputs, resolve_status
from app.features.checkins.schemas import CheckinStatus, ExemptReason
from app.features.leaves.schemas import DayPart

HCM = "Asia/Ho_Chi_Minh"
TUESDAY = date(2026, 11, 17)  # Thứ Ba
SATURDAY = date(2026, 11, 21)
DEADLINE = deadline_at_utc(TUESDAY, time(9, 0), HCM)  # 02:00 UTC


def at_hcm(hour: int, minute: int = 0, second: int = 0, *, day: date = TUESDAY) -> datetime:
    """Thời điểm UTC tương ứng một giờ địa phương Việt Nam của `day` (chuyển đổi bằng zoneinfo, không tự cộng trừ giờ)."""
    local = datetime(day.year, day.month, day.day, hour, minute, second, tzinfo=ZoneInfo(HCM))
    return local.astimezone(timezone.utc)


def make_inputs(**overrides) -> StatusInputs:
    base = dict(
        is_active=True,
        business_weekday=TUESDAY.isoweekday(),
        schedule_weekdays=frozenset({1, 2, 3, 4, 5}),
        is_holiday=False,
        leave_parts=(),
        confirmed_at=None,
        deadline_at=DEADLINE,
    )
    base.update(overrides)
    return StatusInputs(**base)


def test_tc01_confirmed_at_0845_is_on_time() -> None:
    result = resolve_status(make_inputs(confirmed_at=at_hcm(8, 45)), now=at_hcm(9, 5))
    assert result.status == CheckinStatus.ON_TIME
    assert not result.is_overdue


def test_confirmed_exactly_at_deadline_is_on_time() -> None:
    assert resolve_status(make_inputs(confirmed_at=DEADLINE), now=at_hcm(9, 5)).status == CheckinStatus.ON_TIME


def test_confirmed_one_second_after_deadline_is_late() -> None:
    late = at_hcm(9, 0, 1)
    assert resolve_status(make_inputs(confirmed_at=late), now=at_hcm(9, 5)).status == CheckinStatus.LATE


def test_tc03_confirmed_at_0910_is_late() -> None:
    assert resolve_status(make_inputs(confirmed_at=at_hcm(9, 10)), now=at_hcm(9, 30)).status == CheckinStatus.LATE


def test_tc02_not_confirmed_at_0905_is_overdue() -> None:
    result = resolve_status(make_inputs(), now=at_hcm(9, 5))
    assert result.status == CheckinStatus.NOT_CHECKED_IN
    assert result.is_overdue


def test_not_confirmed_before_deadline_is_not_yet_overdue() -> None:
    result = resolve_status(make_inputs(), now=at_hcm(8, 30))
    assert result.status == CheckinStatus.NOT_CHECKED_IN
    assert not result.is_overdue


def test_not_overdue_exactly_at_deadline() -> None:
    """Đúng 09:00:00 vẫn còn hạn; chỉ sau mốc này mới quá hạn."""
    assert not resolve_status(make_inputs(), now=DEADLINE).is_overdue


def test_tc05_full_day_leave_is_exempt() -> None:
    result = resolve_status(make_inputs(leave_parts=(DayPart.FULL,)), now=at_hcm(9, 5))
    assert (result.status, result.exempt_reason) == (CheckinStatus.EXEMPT, ExemptReason.LEAVE)


def test_tc16_morning_leave_is_exempt() -> None:
    result = resolve_status(make_inputs(leave_parts=(DayPart.MORNING,)), now=at_hcm(9, 5))
    assert (result.status, result.exempt_reason) == (CheckinStatus.EXEMPT, ExemptReason.LEAVE)


def test_tc17_afternoon_leave_still_requires_morning_checkin() -> None:
    result = resolve_status(make_inputs(leave_parts=(DayPart.AFTERNOON,)), now=at_hcm(9, 5))
    assert result.status == CheckinStatus.NOT_CHECKED_IN
    assert result.is_overdue


def test_tc06_inactive_employee_is_exempt() -> None:
    result = resolve_status(make_inputs(is_active=False), now=at_hcm(9, 5))
    assert (result.status, result.exempt_reason) == (CheckinStatus.EXEMPT, ExemptReason.INACTIVE)


def test_tc13_weekend_is_exempt() -> None:
    result = resolve_status(make_inputs(business_weekday=SATURDAY.isoweekday()), now=at_hcm(9, 5))
    assert (result.status, result.exempt_reason) == (CheckinStatus.EXEMPT, ExemptReason.NOT_WORKING_DAY)


def test_holiday_is_exempt_and_takes_precedence_over_leave() -> None:
    result = resolve_status(make_inputs(is_holiday=True, leave_parts=(DayPart.FULL,)), now=at_hcm(9, 5))
    assert (result.status, result.exempt_reason) == (CheckinStatus.EXEMPT, ExemptReason.HOLIDAY)


def test_custom_schedule_with_saturday_makes_saturday_required() -> None:
    inputs = make_inputs(business_weekday=SATURDAY.isoweekday(), schedule_weekdays=frozenset({1, 2, 3, 4, 5, 6}))
    assert resolve_status(inputs, now=at_hcm(9, 5)).status == CheckinStatus.NOT_CHECKED_IN


def test_existing_checkin_beats_later_leave_approval() -> None:
    """Nhân viên đã xác nhận rồi mới được duyệt phép: bản ghi xác nhận vẫn là sự thật, không bị đổi thành miễn trừ."""
    inputs = make_inputs(confirmed_at=at_hcm(8, 45), leave_parts=(DayPart.FULL,))
    assert resolve_status(inputs, now=at_hcm(9, 30)).status == CheckinStatus.ON_TIME


def test_existing_checkin_beats_later_deactivation() -> None:
    inputs = make_inputs(confirmed_at=at_hcm(8, 45), is_active=False)
    assert resolve_status(inputs, now=at_hcm(9, 30)).status == CheckinStatus.ON_TIME


def test_at_hcm_helper_matches_utc_deadline() -> None:
    """Kiểm tra chính hàm trợ giúp của test: 09:00 giờ Việt Nam phải đúng bằng mốc 02:00 UTC."""
    assert at_hcm(9, 0) == DEADLINE
