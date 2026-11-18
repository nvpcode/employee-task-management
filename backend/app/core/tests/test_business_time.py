"""Test quy đổi giờ nghiệp vụ (`app.core.business_time`, docs/spec.md TC12)."""

from datetime import date, datetime, time, timezone

import pytest

from app.core.business_time import deadline_at_utc, get_zone, parse_hhmm, to_business_date

HCM = "Asia/Ho_Chi_Minh"


def test_deadline_9am_ho_chi_minh_is_2am_utc() -> None:
    """TC12: 09:00 giờ Việt Nam (UTC+7) là 02:00 UTC, không lệch."""
    assert deadline_at_utc(date(2026, 11, 17), time(9, 0), HCM) == datetime(2026, 11, 17, 2, 0, tzinfo=timezone.utc)


def test_business_date_crosses_utc_midnight() -> None:
    """18:00 UTC ngày 17/11 là 01:00 ngày 18/11 ở Việt Nam."""
    assert to_business_date(datetime(2026, 11, 17, 18, 0, tzinfo=timezone.utc), HCM) == date(2026, 11, 18)
    assert to_business_date(datetime(2026, 11, 17, 16, 59, tzinfo=timezone.utc), HCM) == date(2026, 11, 17)


def test_deadline_boundary_comparison() -> None:
    """Mốc hạn chính xác theo giây: 08:59:59 còn hạn, 09:00:00 vẫn đúng hạn, 09:00:01 đã trễ."""
    deadline = deadline_at_utc(date(2026, 11, 17), time(9, 0), HCM)
    before = datetime(2026, 11, 17, 1, 59, 59, tzinfo=timezone.utc)
    exact = datetime(2026, 11, 17, 2, 0, 0, tzinfo=timezone.utc)
    after = datetime(2026, 11, 17, 2, 0, 1, tzinfo=timezone.utc)
    assert before <= deadline
    assert exact <= deadline
    assert after > deadline


def test_other_timezone_gives_different_utc_deadline() -> None:
    """Cùng hạn 09:00 nhưng múi giờ khác (UTC+9) thì UTC khác: chứng tỏ múi giờ được áp dụng thật."""
    assert deadline_at_utc(date(2026, 11, 17), time(9, 0), "Asia/Tokyo") == datetime(
        2026, 11, 17, 0, 0, tzinfo=timezone.utc
    )


def test_parse_hhmm() -> None:
    assert parse_hhmm("09:00") == time(9, 0)
    assert parse_hhmm("00:05") == time(0, 5)


@pytest.mark.parametrize("value", ["9", "25:00", "09:60", "09-00", ""])
def test_parse_hhmm_rejects_bad_format(value: str) -> None:
    with pytest.raises(ValueError):
        parse_hhmm(value)


def test_unknown_timezone_raises_value_error() -> None:
    with pytest.raises(ValueError):
        get_zone("Mars/Olympus")
