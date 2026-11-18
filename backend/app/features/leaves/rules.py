"""Quy tắc nghỉ phép thuần (docs/spec.md §3.6, TC05/TC16/TC17): nghỉ nào miễn check-in, hai đơn nào xung đột.

Ngày dạng chuỗi `YYYY-MM-DD` nên so sánh chữ cái cũng là so sánh thời gian. Không I/O, dễ test.
"""

from dataclasses import dataclass

from app.features.leaves.schemas import DayPart


@dataclass(frozen=True)
class LeaveRange:
    """Khoảng ngày nghỉ của một đơn."""

    from_date: str
    to_date: str
    day_part: DayPart


def covers_checkin_deadline(day_part: DayPart) -> bool:
    """Nghỉ cả ngày hoặc buổi sáng phủ mốc hạn 09:00 nên được miễn; nghỉ buổi chiều thì vẫn phải check-in buổi sáng."""
    return day_part in (DayPart.FULL, DayPart.MORNING)


def applies_on(leave: LeaveRange, iso_date: str) -> bool:
    """Đơn nghỉ có bao gồm ngày `iso_date` không."""
    return leave.from_date <= iso_date <= leave.to_date


def parts_overlap(first: DayPart, second: DayPart) -> bool:
    """Hai phần ngày có chồng nhau không: cả ngày chồng với mọi phần; sáng và chiều của cùng một ngày thì không chồng."""
    if DayPart.FULL in (first, second):
        return True
    return first == second


def ranges_conflict(first: LeaveRange, second: LeaveRange) -> bool:
    """Hai đơn nghỉ của cùng một người có xung đột (chồng thời gian) không.

    Khoảng ngày không giao nhau ⇒ không xung đột. Nếu cả hai chỉ một ngày và trùng ngày đó thì xét phần ngày
    (cho phép nghỉ sáng + nghỉ chiều cùng ngày). Có đơn nhiều ngày thì luôn là nghỉ cả ngày nên xung đột.
    """
    if first.from_date > second.to_date or second.from_date > first.to_date:
        return False
    both_single_day = first.from_date == first.to_date and second.from_date == second.to_date
    if both_single_day:
        return parts_overlap(first.day_part, second.day_part)
    return True
