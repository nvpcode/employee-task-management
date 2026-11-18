"""Hàm bảo mật thuần: băm mật khẩu Argon2id, token phiên JWT, mã CSRF (docs/spec.md §3.1, §11.1).

Module này không đụng DB hay HTTP; việc đặt cookie nằm ở `features/auth/cookies.py`.
Các hàm băm/kiểm tra mật khẩu tốn CPU (~50 ms): nơi gọi trong code async phải bọc `asyncio.to_thread`.
"""

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

_JWT_ALGORITHM = "HS256"

# Tham số mặc định của argon2-cffi là Argon2id với cấu hình khuyến nghị (RFC 9106).
_hasher = PasswordHasher()

# Băm giả để vẫn tốn thời gian xác minh khi email không tồn tại, tránh lộ tài khoản qua độ trễ phản hồi.
_DUMMY_HASH = _hasher.hash("mat-khau-gia-de-can-bang-thoi-gian")


@dataclass(frozen=True)
class TokenPayload:
    """Nội dung đã xác minh của token phiên."""

    subject: str  # `employees._id` dạng chuỗi
    token_version: int  # so với `employees.token_version` để thu hồi phiên cũ khi đổi mật khẩu


def hash_password(password: str) -> str:
    """Băm mật khẩu bằng Argon2id; kết quả đã chứa salt và tham số."""
    return _hasher.hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Trả về True nếu mật khẩu khớp hash; hash hỏng hoặc không khớp đều trả False."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def verify_dummy_password(password: str) -> None:
    """Tốn thời gian tương đương một lần xác minh thật; dùng khi email không tồn tại."""
    verify_password(_DUMMY_HASH, password)


def password_needs_rehash(password_hash: str) -> bool:
    """True nếu hash dùng tham số cũ, nên băm lại ngay sau khi đăng nhập thành công."""
    return _hasher.check_needs_rehash(password_hash)


def create_access_token(
    *,
    subject: str,
    token_version: int,
    secret: str,
    expires_minutes: int,
    now: datetime,
) -> str:
    """Tạo JWT phiên đăng nhập. `now` được truyền vào để dễ kiểm thử."""
    claims = {
        "sub": subject,
        "ver": token_version,
        "iat": now,
        "exp": now + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(claims, secret, algorithm=_JWT_ALGORITHM)


def decode_access_token(token: str, secret: str) -> TokenPayload | None:
    """Giải mã và xác minh chữ ký + hạn của token; trả None nếu không hợp lệ hoặc hết hạn."""
    try:
        claims = jwt.decode(token, secret, algorithms=[_JWT_ALGORITHM], options={"require": ["sub", "ver", "exp"]})
    except jwt.PyJWTError:
        return None
    return TokenPayload(subject=str(claims["sub"]), token_version=int(claims["ver"]))


def generate_csrf_token() -> str:
    """Sinh mã CSRF ngẫu nhiên cho cơ chế double-submit cookie."""
    return secrets.token_urlsafe(32)
