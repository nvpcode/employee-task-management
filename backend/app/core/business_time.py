"""Quy đổi thời gian nghiệp vụ (docs/spec.md §6.2): lưu UTC, áp quy tắc theo múi giờ của lịch làm việc.

Hàm thuần, không I/O. Server luôn tự quyết định "hôm nay" và "đúng giờ hay trễ"; không tin giờ do trình duyệt gửi.
"""

from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def get_zone(tz_name: str) -> ZoneInfo:
    """Lấy múi giờ theo tên IANA (ví dụ `Asia/Ho_Chi_Minh`); tên sai ném `ValueError` (thay vì lỗi riêng của thư viện)."""
    try:
        return ZoneInfo(tz_name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"Múi giờ không hợp lệ: {tz_name}") from exc


def parse_hhmm(value: str) -> time:
    """Đọc giờ dạng `HH:MM` (24 giờ); sai định dạng ném `ValueError`."""
    try:
        parsed = datetime.strptime(value, "%H:%M")
    except ValueError as exc:
        raise ValueError(f"Giờ phải có dạng HH:MM, nhận được: {value!r}") from exc
    return parsed.time()


def to_business_date(moment_utc: datetime, tz_name: str) -> date:
    """Ngày nghiệp vụ của một thời điểm UTC theo múi giờ cho trước.

    Ví dụ: 18:00 UTC ngày 17/11 là 01:00 ngày 18/11 giờ Việt Nam, nên ngày nghiệp vụ là 18/11 (không phải 17/11).
    """
    return moment_utc.astimezone(get_zone(tz_name)).date()


def deadline_at_utc(business_date: date, deadline: time, tz_name: str) -> datetime:
    """Thời điểm hết hạn xác nhận của một ngày nghiệp vụ, quy về UTC.

    Ví dụ: hạn 09:00 ngày 17/11/2026 giờ `Asia/Ho_Chi_Minh` (UTC+7) là 02:00 UTC cùng ngày.
    """
    local = datetime.combine(business_date, deadline, tzinfo=get_zone(tz_name))
    return local.astimezone(timezone.utc)


def to_iso_date(value: date) -> str:
    """Chuỗi ngày `YYYY-MM-DD` dùng làm `business_date` trong DB (so sánh theo thứ tự chữ cái đúng thứ tự thời gian)."""
    return value.isoformat()
