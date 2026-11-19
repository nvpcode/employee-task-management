"""Quy tắc thời gian và khóa chống trùng của thông báo (docs/spec.md §9.2). Hàm thuần, không I/O."""

from datetime import date, datetime, timedelta

from app.core.business_time import deadline_at_utc, parse_hhmm

_BACKOFF_FACTOR = 5  # mỗi lần thử lại chờ gấp 5 lần lần trước: 60s, 300s, 1500s...


def rule_due_at(business_date: date, hhmm: str, tz_name: str) -> datetime:
    """Thời điểm (UTC) đến giờ nhắc của một quy tắc trong một ngày nghiệp vụ.

    Ví dụ: 09:05 ngày 17/11/2026 giờ `Asia/Ho_Chi_Minh` là 02:05 UTC. Dùng lại phép đổi giờ của hạn check-in nên không lệch UTC.
    """
    return deadline_at_utc(business_date, parse_hhmm(hhmm), tz_name)


def is_within_window(now: datetime, due_at: datetime, catchup_minutes: int) -> bool:
    """Đã đến giờ nhắc nhưng chưa quá thời hạn chạy bù.

    Chạy bù để vẫn nhắc nếu Beat bỏ lỡ vài phút (khởi động lại, nghẽn), nhưng không nhắc quá muộn gây phiền vô nghĩa.
    """
    return due_at <= now < due_at + timedelta(minutes=catchup_minutes)


def build_idempotency_key(recipient_code: str, business_date: str, rule_code: str, level: int) -> str:
    """Khóa chống trùng, ví dụ `EMP001:2026-11-17:DAILY_REMINDER_1:1` (docs/spec.md §7.3).

    Một người nhận chỉ có tối đa một thông báo cho mỗi (ngày, quy tắc): Beat chạy lặp hay worker nhận hai lần đều không gửi trùng.
    """
    return f"{recipient_code}:{business_date}:{rule_code}:{level}"


def retry_delay_seconds(attempts_made: int, base_seconds: int) -> int:
    """Số giây chờ trước lần thử tiếp theo, sau `attempts_made` (>= 1) lần đã thử."""
    return base_seconds * _BACKOFF_FACTOR ** max(0, attempts_made - 1)


def can_retry(attempts_made: int, max_attempts: int) -> bool:
    """Còn được thử lại không (giới hạn số lần, không thử vô hạn: TC09)."""
    return attempts_made < max_attempts
