"""Tiện ích thời gian. Mọi thời điểm lưu DB là UTC (spec §6.2); chuyển múi giờ nghiệp vụ khi áp quy tắc."""

from datetime import datetime, timezone


def utcnow() -> datetime:
    """Thời điểm hiện tại, có tzinfo UTC (không dùng `datetime.utcnow()` vì trả về giá trị naive)."""
    return datetime.now(timezone.utc)
