"""Đổi khoảng ngày nghiệp vụ (`Asia/Ho_Chi_Minh`) sang khoảng thời điểm UTC để lọc `created_at`/`logged_in_at`."""

from datetime import date, datetime, time, timedelta

from app.core.business_time import deadline_at_utc
from app.core.errors import validation_error

_MIDNIGHT = time(0, 0)


def utc_range(from_date: date | None, to_date: date | None, tz_name: str) -> dict[str, datetime]:
    """Trả điều kiện Mongo `{"$gte": ..., "$lt": ...}` (bỏ khóa nào không có ngày tương ứng).

    `to_date` tính trọn ngày: cận trên là 00:00 của ngày kế tiếp (loại trừ). Nhờ vậy bản ghi lúc 23:30 giờ Việt Nam
    (16:30 UTC) vẫn thuộc đúng ngày, và 00:30 sáng hôm sau (17:30 UTC hôm trước) thuộc ngày hôm sau.
    """
    if from_date and to_date and from_date > to_date:
        raise validation_error("Ngày bắt đầu phải trước hoặc bằng ngày kết thúc.", {"field": "from_date"})
    bounds: dict[str, datetime] = {}
    if from_date:
        bounds["$gte"] = deadline_at_utc(from_date, _MIDNIGHT, tz_name)
    if to_date:
        bounds["$lt"] = deadline_at_utc(to_date + timedelta(days=1), _MIDNIGHT, tz_name)
    return bounds
