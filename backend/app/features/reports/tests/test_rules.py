"""Test giới hạn khoảng ngày của báo cáo (`rules.py`)."""

from datetime import date

import pytest

from app.core.errors import AppError
from app.features.reports.rules import (
    MAX_EMPLOYEE_DAYS,
    MAX_RANGE_DAYS,
    days_to_scan,
    ensure_workload_within_limit,
    resolve_range,
)

TODAY = date(2026, 11, 18)


def test_range_defaults_to_today() -> None:
    assert resolve_range(None, None, TODAY) == (TODAY, TODAY)


def test_range_with_single_endpoint_is_that_day() -> None:
    assert resolve_range(date(2026, 11, 10), None, TODAY) == (date(2026, 11, 10), date(2026, 11, 10))
    assert resolve_range(None, date(2026, 11, 12), TODAY) == (date(2026, 11, 12), date(2026, 11, 12))


def test_range_rejects_reversed_dates() -> None:
    with pytest.raises(AppError) as exc:
        resolve_range(date(2026, 11, 10), date(2026, 11, 9), TODAY)
    assert exc.value.status_code == 422


def test_range_allows_exactly_max_days_and_rejects_one_more() -> None:
    start = date(2026, 10, 1)
    assert resolve_range(start, date(2026, 10, MAX_RANGE_DAYS), TODAY) == (start, date(2026, 10, MAX_RANGE_DAYS))
    with pytest.raises(AppError) as exc:
        resolve_range(start, date(2026, 11, 1), TODAY)  # 32 ngày
    assert exc.value.status_code == 422


def test_days_to_scan_is_inclusive_and_ascending() -> None:
    assert days_to_scan(date(2026, 11, 16), date(2026, 11, 18), TODAY) == [
        date(2026, 11, 16),
        date(2026, 11, 17),
        date(2026, 11, 18),
    ]


def test_days_to_scan_drops_future_days() -> None:
    """Ngày tương lai không được tính, nếu không mọi người bị đếm là "chưa xác nhận" làm sai tỷ lệ."""
    assert days_to_scan(date(2026, 11, 17), date(2026, 11, 25), TODAY) == [date(2026, 11, 17), TODAY]


def test_days_to_scan_empty_when_range_entirely_in_future() -> None:
    assert days_to_scan(date(2026, 11, 19), date(2026, 11, 20), TODAY) == []


def test_workload_limit() -> None:
    ensure_workload_within_limit(MAX_EMPLOYEE_DAYS // 31, 31)  # sát trần vẫn được
    with pytest.raises(AppError) as exc:
        ensure_workload_within_limit(MAX_EMPLOYEE_DAYS, 2)
    assert exc.value.status_code == 422
