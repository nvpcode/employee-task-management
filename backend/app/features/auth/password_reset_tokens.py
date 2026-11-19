"""Hàm thuần cho token đặt lại mật khẩu: sinh, băm, tính hạn (không I/O để test dễ).

Token thô chỉ tồn tại trong email gửi cho người dùng và trong bộ nhớ lúc xử lý; DB chỉ giữ băm SHA-256.
Dùng SHA-256 (không cần Argon2) vì token có 256 bit ngẫu nhiên, không thể dò từ điển; băm nhanh để tra cứu theo băm.
"""

import hashlib
import secrets
from datetime import datetime, timedelta


def generate_reset_token() -> str:
    """Token ngẫu nhiên an toàn mật mã (32 byte, dạng URL-safe) để nhúng vào liên kết email."""
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    """Băm SHA-256 dạng hex; đây là giá trị duy nhất được lưu và dùng để tra cứu."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def compute_expiry(now: datetime, expire_minutes: int) -> datetime:
    """Thời điểm token hết hạn, tính từ lúc phát hành."""
    return now + timedelta(minutes=expire_minutes)


def is_expired(expires_at: datetime, now: datetime) -> bool:
    """Token hết hạn từ đúng thời điểm `expires_at` (khớp điều kiện `expires_at > now` khi truy vấn)."""
    return expires_at <= now
