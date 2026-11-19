"""Các dependency rate limit riêng cho endpoint xác thực; gắn vào route bằng `dependencies=[Depends(...)]`.

Đăng nhập bị giới hạn hai chiều độc lập: theo IP (chặn một nguồn thử nhiều tài khoản) và theo email
(chặn dò mật khẩu một tài khoản từ nhiều IP). Phản hồi 429 giống nhau cho cả hai nên không lộ email có tồn tại hay không.
"""

from fastapi import Request

from app.core.config import Settings
from app.core.rate_limit import hash_key, ip_key, rate_limit
from app.core.security import decode_access_token
from app.features.auth.cookies import ACCESS_COOKIE


async def _login_email_key(request: Request, settings: Settings) -> str | None:
    """Khóa theo email trong body (đã chuẩn hóa + băm). Body sai định dạng thì bỏ qua: để validation trả 422 như thường."""
    try:
        body = await request.json()
    except ValueError:
        return None
    email = body.get("email") if isinstance(body, dict) else None
    return hash_key(email) if isinstance(email, str) and email.strip() else None


async def _session_user_key(request: Request, settings: Settings) -> str | None:
    """Khóa theo tài khoản của phiên hiện tại; không đọc được phiên thì dùng IP.

    Chỉ giải mã token để lấy khóa đếm (không thay thế xác thực thật ở `get_current_user`): token giả chỉ khiến
    kẻ gửi bị tính vào bộ đếm IP của chính nó.
    """
    token = request.cookies.get(ACCESS_COOKIE)
    payload = decode_access_token(token, settings.jwt_secret) if token else None
    if payload is not None:
        return f"user:{payload.subject}"
    return await ip_key(request, settings)


async def _forgot_email_key(request: Request, settings: Settings) -> str | None:
    """Khóa theo email trong body của `forgot-password` (đã băm). Áp cho mọi email, kể cả không tồn tại, để không lộ tài khoản."""
    return await _login_email_key(request, settings)


login_ip_limit = rate_limit(
    "login_ip",
    ip_key,
    limit=lambda s: s.rate_limit_login_ip_max,
    window=lambda s: s.rate_limit_login_ip_window_seconds,
)

login_email_limit = rate_limit(
    "login_email",
    _login_email_key,
    limit=lambda s: s.rate_limit_login_email_max,
    window=lambda s: s.rate_limit_login_email_window_seconds,
)

change_password_limit = rate_limit(
    "change_password",
    _session_user_key,
    limit=lambda s: s.rate_limit_change_password_max,
    window=lambda s: s.rate_limit_change_password_window_seconds,
)

forgot_password_ip_limit = rate_limit(
    "forgot_password_ip",
    ip_key,
    limit=lambda s: s.rate_limit_forgot_ip_max,
    window=lambda s: s.rate_limit_forgot_ip_window_seconds,
)

forgot_password_email_limit = rate_limit(
    "forgot_password_email",
    _forgot_email_key,
    limit=lambda s: s.rate_limit_forgot_email_max,
    window=lambda s: s.rate_limit_forgot_email_window_seconds,
)

reset_password_ip_limit = rate_limit(
    "reset_password_ip",
    ip_key,
    limit=lambda s: s.rate_limit_reset_ip_max,
    window=lambda s: s.rate_limit_reset_ip_window_seconds,
)

# Bộ đếm riêng cho `reset-password/verify`: mở trang không làm mất lượt gửi mật khẩu mới, nhưng vẫn giới hạn số lần đoán token.
reset_password_verify_ip_limit = rate_limit(
    "reset_password_verify_ip",
    ip_key,
    limit=lambda s: s.rate_limit_reset_verify_ip_max,
    window=lambda s: s.rate_limit_reset_verify_ip_window_seconds,
)
