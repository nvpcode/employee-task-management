"""Test quy tắc nghỉ phép thuần: miễn check-in theo phần ngày và xung đột giữa các đơn (TC05, TC16, TC17)."""

import pytest

from app.features.leaves.rules import LeaveRange, applies_on, covers_checkin_deadline, parts_overlap, ranges_conflict
from app.features.leaves.schemas import DayPart


def day(date: str, part: DayPart = DayPart.FULL) -> LeaveRange:
    return LeaveRange(date, date, part)


@pytest.mark.parametrize(
    ("part", "expected"),
    [(DayPart.FULL, True), (DayPart.MORNING, True), (DayPart.AFTERNOON, False)],
)
def test_only_full_and_morning_leave_cover_the_deadline(part: DayPart, expected: bool) -> None:
    """TC16: nghỉ sáng được miễn. TC17: nghỉ chiều vẫn phải check-in buổi sáng."""
    assert covers_checkin_deadline(part) is expected


def test_applies_on_is_inclusive_on_both_ends() -> None:
    leave = LeaveRange("2026-11-16", "2026-11-18", DayPart.FULL)
    assert applies_on(leave, "2026-11-16")
    assert applies_on(leave, "2026-11-17")
    assert applies_on(leave, "2026-11-18")
    assert not applies_on(leave, "2026-11-15")
    assert not applies_on(leave, "2026-11-19")


def test_morning_and_afternoon_of_same_day_do_not_conflict() -> None:
    assert not ranges_conflict(day("2026-11-17", DayPart.MORNING), day("2026-11-17", DayPart.AFTERNOON))


def test_same_half_day_conflicts() -> None:
    assert ranges_conflict(day("2026-11-17", DayPart.MORNING), day("2026-11-17", DayPart.MORNING))


def test_full_day_conflicts_with_any_part_of_same_day() -> None:
    assert ranges_conflict(day("2026-11-17"), day("2026-11-17", DayPart.AFTERNOON))
    assert ranges_conflict(day("2026-11-17", DayPart.MORNING), day("2026-11-17"))


def test_disjoint_ranges_do_not_conflict() -> None:
    assert not ranges_conflict(LeaveRange("2026-11-16", "2026-11-17", DayPart.FULL), day("2026-11-18"))


def test_multi_day_range_conflicts_with_half_day_inside_it() -> None:
    span = LeaveRange("2026-11-16", "2026-11-18", DayPart.FULL)
    assert ranges_conflict(span, day("2026-11-17", DayPart.MORNING))


def test_adjacent_ranges_sharing_an_endpoint_conflict() -> None:
    assert ranges_conflict(LeaveRange("2026-11-16", "2026-11-17", DayPart.FULL), LeaveRange("2026-11-17", "2026-11-19", DayPart.FULL))


def test_parts_overlap_is_symmetric() -> None:
    for first in DayPart:
        for second in DayPart:
            assert parts_overlap(first, second) == parts_overlap(second, first)
