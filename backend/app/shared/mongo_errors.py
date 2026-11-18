"""Đọc thông tin từ lỗi của MongoDB để trả lỗi nghiệp vụ rõ ràng."""

from pymongo.errors import DuplicateKeyError


def duplicate_field(exc: DuplicateKeyError) -> str:
    """Tên trường vi phạm unique index (ví dụ `email`, `employee_code`, `code`); `unknown` nếu không xác định."""
    key_pattern = (exc.details or {}).get("keyPattern") or {}
    return next(iter(key_pattern), "unknown")
