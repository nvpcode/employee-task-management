"""Giới hạn và quy tắc khoảng ngày của báo cáo check-in. Hàm thuần, không I/O, test không cần DB.

Vì "chưa xác nhận" và "miễn trừ" không có document trong DB (docs/spec.md §7.4, TC18), báo cáo phải suy ra trạng thái cho
từng cặp (nhân viên, ngày). Chi phí tỷ lệ với số cặp đó nên cần chặn trên để một request không quét vô hạn.
"""

from datetime import date, timedelta

from app.core.errors import validation_error

MAX_RANGE_DAYS = 31  # tối đa 31 ngày mỗi lần xem (khoảng một tháng lịch)
MAX_EMPLOYEE_DAYS = 20_000  # trần số cặp nhân viên x ngày phải suy ra trạng thái trong một request
MAX_PROBLEM_ROWS = 200  # số dòng tối đa trả trong danh sách người chưa xác nhận/trễ (phần còn lại báo qua `items_total`)


def resolve_range(from_date: date | None, to_date: date | None, today: date) -> tuple[date, date]:
    """Chuẩn hóa khoảng ngày được yêu cầu: bỏ trống thì lấy hôm nay; sai thứ tự hoặc quá dài thì lỗi 422.

    Chỉ nhập một đầu mút thì đầu kia lấy cùng ngày (xem đúng một ngày) để hành vi dễ đoán.
    """
    start = from_date or to_date or today
    end = to_date or from_date or today
    if end < start:
        raise validation_error("Ngày kết thúc không được trước ngày bắt đầu.")
    if (end - start).days + 1 > MAX_RANGE_DAYS:
        raise validation_error(f"Khoảng ngày tối đa {MAX_RANGE_DAYS} ngày.", {"max_days": MAX_RANGE_DAYS})
    return start, end


def days_to_scan(start: date, end: date, today: date) -> list[date]:
    """Các ngày thực sự cần tổng hợp: từ `start` đến `min(end, today)`.

    Ngày tương lai bị bỏ vì chưa ai có thể đã xác nhận; nếu tính, mọi người sẽ bị đếm là "chưa xác nhận" làm sai tỷ lệ.
    """
    last = min(end, today)
    if last < start:
        return []
    return [start + timedelta(days=offset) for offset in range((last - start).days + 1)]


def ensure_workload_within_limit(employee_count: int, day_count: int) -> None:
    """Chặn request có số cặp nhân viên x ngày quá lớn; người dùng cần thu hẹp khoảng ngày hoặc lọc phòng ban."""
    if employee_count * day_count > MAX_EMPLOYEE_DAYS:
        raise validation_error(
            "Phạm vi báo cáo quá lớn. Hãy rút ngắn khoảng ngày hoặc lọc theo phòng ban/nhân viên.",
            {"max_employee_days": MAX_EMPLOYEE_DAYS},
        )
