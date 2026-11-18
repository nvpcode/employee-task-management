"""Chống CSRF theo kiểu double-submit cookie (docs/spec.md §3.1, §11.1).

Chỉ cần với request đổi dữ liệu mà trình duyệt tự gắn cookie phiên. Request chưa có cookie phiên
không dựa vào cookie nên không có rủi ro CSRF.
"""

import hmac

from fastapi import Request

from app.core.errors import csrf_failed
from app.features.auth.cookies import ACCESS_COOKIE, CSRF_COOKIE, CSRF_HEADER

_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
_EXEMPT_PATHS = frozenset({"/api/v1/auth/login"})  # đăng nhập chưa có mã CSRF; cookie cũ (nếu có) sẽ bị ghi đè


async def csrf_protect(request: Request) -> None:
    """Dependency áp cho toàn bộ API v1: phương thức thay đổi dữ liệu phải gửi header khớp cookie CSRF."""
    if request.method in _SAFE_METHODS or request.url.path in _EXEMPT_PATHS:
        return
    if ACCESS_COOKIE not in request.cookies:
        return

    cookie_token = request.cookies.get(CSRF_COOKIE)
    header_token = request.headers.get(CSRF_HEADER)
    if not cookie_token or not header_token or not hmac.compare_digest(cookie_token, header_token):
        raise csrf_failed()
