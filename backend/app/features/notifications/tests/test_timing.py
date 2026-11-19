"""Test quy tắc thời gian thông báo: giờ nhắc theo UTC (TC12), cửa sổ chạy bù, khóa chống trùng (TC07), backoff (TC09)."""

from datetime import date, datetime, timezone

import pytest

from app.features.notifications.timing import (
    build_idempotency_key,
    can_retry,
    is_within_window,
    retry_delay_seconds,
    rule_due_at,
)

TZ = "Asia/Ho_Chi_Minh"


def utc(hour: int, minute: int = 0, second: int = 0) -> datetime:
    return datetime(2026, 11, 17, hour, minute, second, tzinfo=timezone.utc)


def test_due_time_is_converted_from_business_timezone_to_utc() -> None:
    """09:05 giờ Việt Nam (UTC+7) là 02:05 UTC, không lệch múi giờ."""
    assert rule_due_at(date(2026, 11, 17), "09:05", TZ) == utc(2, 5)


def test_window_opens_exactly_at_due_time_and_closes_after_catchup() -> None:
    due = utc(2, 5)
    assert not is_within_window(utc(2, 4, 59), due, 60)
    assert is_within_window(utc(2, 5), due, 60)
    assert is_within_window(utc(3, 4, 59), due, 60)
    assert not is_within_window(utc(3, 5), due, 60)  # quá hạn chạy bù thì không nhắc nữa


def test_idempotency_key_matches_spec_format() -> None:
    assert build_idempotency_key("EMP001", "2026-11-17", "DAILY_REMINDER_1", 1) == "EMP001:2026-11-17:DAILY_REMINDER_1:1"


def test_same_recipient_date_and_rule_always_give_the_same_key() -> None:
    assert build_idempotency_key("EMP001", "2026-11-17", "DAILY_REMINDER_1", 1) == build_idempotency_key(
        "EMP001", "2026-11-17", "DAILY_REMINDER_1", 1
    )
    assert build_idempotency_key("EMP001", "2026-11-17", "DAILY_REMINDER_2", 2) != build_idempotency_key(
        "EMP001", "2026-11-17", "DAILY_REMINDER_1", 1
    )


@pytest.mark.parametrize(("attempt", "expected"), [(1, 60), (2, 300), (3, 1500)])
def test_retry_backoff_grows_geometrically(attempt: int, expected: int) -> None:
    assert retry_delay_seconds(attempt, 60) == expected


def test_retries_are_bounded() -> None:
    assert can_retry(1, 3) and can_retry(2, 3)
    assert not can_retry(3, 3)  # TC09: không thử vô hạn
