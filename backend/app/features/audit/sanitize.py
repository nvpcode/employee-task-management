"""Che trường nhạy cảm trong `changes` trước khi trả ra API.

Hiện không nơi nào ghi mật khẩu/hash/token vào audit; bộ lọc này là lớp phòng thủ thứ hai, để một lỗi ghi log
trong tương lai không biến màn xem log thành đường rò rỉ bí mật.
"""

from typing import Any

REDACTED = "***"

# So khớp theo "chuỗi con, không phân biệt hoa thường" trên tên khóa, để bắt cả `new_password`, `smtp_pass`, `jwtSecret`...
_SENSITIVE_FRAGMENTS = (
    "password",
    "passwd",
    "hash",
    "token",
    "secret",
    "smtp",
    "authorization",
    "cookie",
    "api_key",
    "apikey",
)


def is_sensitive_key(key: str) -> bool:
    lowered = key.lower()
    return any(fragment in lowered for fragment in _SENSITIVE_FRAGMENTS)


def redact(value: Any) -> Any:
    """Sao chép đệ quy dict/list, thay giá trị của khóa nhạy cảm bằng `***` (không sửa dữ liệu gốc)."""
    if isinstance(value, dict):
        return {k: (REDACTED if is_sensitive_key(str(k)) else redact(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [redact(item) for item in value]
    return value
