"""Chính sách nghỉ phép thuần (docs/spec.md §3.6): xin bù ngày đã qua, đếm ngày làm việc, quy tắc hủy đơn.

Không I/O, không đọc đồng hồ: người gọi truyền vào `today` (ngày nghiệp vụ) để dễ kiểm thử.
Ngày dạng chuỗi `YYYY-MM-DD` nên so sánh chữ cái cũng là so sánh thời gian.
"""

from collections.abc import Collection
from dataclasses import dataclass, field
from datetime import date, timedelta

from app.features.leaves.schemas import LeaveStatus, LeaveType

# Lý do một ngày trong khoảng nghỉ không tính là ngày làm việc.
SKIP_NOT_WORKING_DAY = "not_working_day"
SKIP_HOLIDAY = "holiday"


def check_start_date(
    *,
    leave_type: LeaveType,
    from_date: date,
    today: date,
    sick_backdate_days: int,
    can_backdate: bool,
) -> str | None:
    """Trả thông báo lỗi nếu ngày bắt đầu không được phép, ngược lại None.

    Vì sao: đơn được duyệt cho ngày đã qua sẽ biến "chưa xác nhận" cũ thành "miễn trừ" và làm sai báo cáo. Nên chỉ
    nghỉ ốm được xin bù trong vài ngày; HR/ADMIN (`can_backdate`) được tạo hộ cho ngày cũ và việc đó có ghi nhật ký.
    """
    if can_backdate:
        return None
    if leave_type == LeaveType.SICK:
        earliest = today - timedelta(days=sick_backdate_days)
        if from_date < earliest:
            return f"Nghỉ ốm chỉ được xin bù tối đa {sick_backdate_days} ngày đã qua. Liên hệ Nhân sự nếu cần hơn."
        return None
    if from_date < today:
        return "Chỉ được xin nghỉ từ hôm nay trở đi. Ngày đã qua cần Nhân sự tạo hộ."
    return None


@dataclass(frozen=True)
class WorkingDays:
    """Kết quả đếm ngày làm việc trong một khoảng nghỉ."""

    count: int
    skipped: list[tuple[str, str]] = field(default_factory=list)  # (ngày, lý do bỏ qua) theo thứ tự thời gian


def working_days_in_range(
    from_date: date, to_date: date, weekdays: Collection[int], holiday_dates: Collection[str]
) -> WorkingDays:
    """Đếm ngày làm việc trong `[from_date, to_date]` theo lịch (`weekdays` kiểu ISO 1..7) và ngày lễ công ty."""
    count = 0
    skipped: list[tuple[str, str]] = []
    day = from_date
    while day <= to_date:
        iso = day.isoformat()
        if day.isoweekday() not in weekdays:
            skipped.append((iso, SKIP_NOT_WORKING_DAY))
        elif iso in holiday_dates:
            skipped.append((iso, SKIP_HOLIDAY))
        else:
            count += 1
        day += timedelta(days=1)
    return WorkingDays(count, skipped)


def is_past(to_date_iso: str, today_iso: str) -> bool:
    """Toàn bộ khoảng nghỉ đã qua (ngày cuối trước hôm nay)."""
    return to_date_iso < today_iso


def owner_may_cancel(status: str, from_date_iso: str, today_iso: str) -> bool:
    """Chủ đơn tự hủy được không: đơn chờ duyệt luôn được; đơn đã duyệt chỉ hủy được TRƯỚC ngày bắt đầu nghỉ.

    Vì sao: hủy đơn đã duyệt khi đã nghỉ sẽ đổi ngược trạng thái các ngày đó. Từ ngày bắt đầu trở đi chỉ HR/ADMIN xử lý.
    """
    if status == LeaveStatus.PENDING.value:
        return True
    return status == LeaveStatus.APPROVED.value and today_iso < from_date_iso


def cancel_requires_note(status: str, from_date_iso: str, today_iso: str) -> bool:
    """HR/ADMIN hủy đơn đã duyệt mà ngày nghỉ đã bắt đầu thì phải ghi lý do (để truy vết)."""
    return status == LeaveStatus.APPROVED.value and from_date_iso <= today_iso
