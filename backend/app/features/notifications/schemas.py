"""Hằng số và kiểu dùng chung của thông báo: mã quy tắc, chính sách người nhận, trạng thái nhật ký gửi."""

from enum import StrEnum

CHANNEL_EMAIL = "email"
TRIGGER_CLOCK = "clock"  # giờ nhắc là một giờ cố định trong ngày (HH:MM) theo múi giờ lịch của nhân viên


class RuleCode(StrEnum):
    """Mã quy tắc nhắc (duy nhất, dùng trong khóa chống trùng)."""

    DAILY_REMINDER_1 = "DAILY_REMINDER_1"
    DAILY_REMINDER_2 = "DAILY_REMINDER_2"
    MANAGER_ESCALATION = "MANAGER_ESCALATION"


class RecipientPolicy(StrEnum):
    EMPLOYEE = "employee"  # gửi cho chính nhân viên chưa xác nhận
    MANAGER = "manager"  # gửi quản lý trực tiếp một thư tổng hợp những người chưa xác nhận


class LogStatus(StrEnum):
    """Vòng đời một thông báo. Trạng thái cuối: sent, cancelled, failed."""

    PENDING = "pending"  # mới tạo, đang chờ worker
    SENDING = "sending"  # worker đã nhận (khóa tạm để không gửi hai lần)
    RETRYING = "retrying"  # lỗi tạm thời, chờ gửi lại
    SENT = "sent"
    CANCELLED = "cancelled"  # điều kiện nhắc không còn đúng lúc gửi (đã xác nhận, được miễn trừ, người nhận nghỉ việc)
    FAILED = "failed"  # lỗi vĩnh viễn hoặc hết số lần thử


FINAL_STATUSES = (LogStatus.SENT, LogStatus.CANCELLED, LogStatus.FAILED)
