"""Quy tắc suy ra trạng thái check-in (docs/spec.md §3.5, §4.3, TC01-TC06, TC13, TC16, TC17). Hàm thuần, không I/O.

Đây là nguồn sự thật DUY NHẤT cho câu hỏi "nhân viên X ngày D đang ở trạng thái nào": API `today`, báo cáo thiếu check-in
và (Phase 3) job nhắc đều phải dùng hàm này để không bao giờ lệch nhau.
"""

from dataclasses import dataclass
from datetime import datetime

from app.features.checkins.schemas import CheckinStatus, ExemptReason
from app.features.leaves.rules import covers_checkin_deadline
from app.features.leaves.schemas import DayPart


@dataclass(frozen=True)
class StatusInputs:
    """Dữ kiện cần để suy ra trạng thái của một nhân viên trong một ngày nghiệp vụ."""

    is_active: bool  # tài khoản còn hoạt động
    business_weekday: int  # thứ của ngày nghiệp vụ, ISO (1 = Thứ Hai ... 7 = Chủ Nhật)
    schedule_weekdays: frozenset[int]  # các ngày làm việc theo lịch hiệu lực của nhân viên
    is_holiday: bool  # ngày lễ của công ty
    leave_parts: tuple[DayPart, ...]  # phần ngày của các đơn nghỉ ĐÃ DUYỆT bao gồm ngày này
    confirmed_at: datetime | None  # thời điểm xác nhận (UTC) nếu đã có bản ghi check-in
    deadline_at: datetime  # hạn xác nhận (UTC)


@dataclass(frozen=True)
class Resolution:
    """Kết quả suy ra: trạng thái, lý do miễn trừ (nếu có) và cờ quá hạn."""

    status: CheckinStatus
    exempt_reason: ExemptReason | None
    is_overdue: bool  # chưa xác nhận VÀ đã quá hạn; luôn False với trạng thái khác


def resolve_status(inputs: StatusInputs, now: datetime) -> Resolution:
    """Suy ra trạng thái check-in.

    Thứ tự ưu tiên:
      1. Đã có bản ghi xác nhận ⇒ `on_time` nếu `confirmed_at <= deadline_at`, ngược lại `late`. Bản ghi xác nhận là sự thật
         đã xảy ra nên thắng mọi lý do miễn trừ (kể cả phép được duyệt hoặc tài khoản bị khóa sau đó).
      2. Miễn trừ, theo thứ tự: tài khoản không hoạt động, ngày lễ, không phải ngày làm việc, có nghỉ phép phủ mốc hạn.
      3. Còn lại ⇒ `not_checked_in`; `is_overdue` bật khi `now` đã qua hạn.

    Tham số:
        now: thời điểm hiện tại (UTC), truyền vào để dễ kiểm thử.
    """
    if inputs.confirmed_at is not None:
        status = CheckinStatus.ON_TIME if inputs.confirmed_at <= inputs.deadline_at else CheckinStatus.LATE
        return Resolution(status, None, False)

    reason = _exempt_reason(inputs)
    if reason is not None:
        return Resolution(CheckinStatus.EXEMPT, reason, False)

    return Resolution(CheckinStatus.NOT_CHECKED_IN, None, now > inputs.deadline_at)


def _exempt_reason(inputs: StatusInputs) -> ExemptReason | None:
    if not inputs.is_active:
        return ExemptReason.INACTIVE
    if inputs.is_holiday:
        return ExemptReason.HOLIDAY
    if inputs.business_weekday not in inputs.schedule_weekdays:
        return ExemptReason.NOT_WORKING_DAY
    if any(covers_checkin_deadline(part) for part in inputs.leave_parts):
        return ExemptReason.LEAVE
    return None
