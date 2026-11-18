"""Đặt/xóa cookie phiên và cookie CSRF (docs/spec.md §3.1).

- `access_token`: JWT, `HttpOnly` để JavaScript không đọc được (chống đánh cắp qua XSS).
- `csrf_token`: không `HttpOnly` để frontend đọc và gửi lại qua header `X-CSRF-Token` (double-submit cookie).
"""

from fastapi import Response

from app.core.config import Settings

ACCESS_COOKIE = "access_token"
CSRF_COOKIE = "csrf_token"
CSRF_HEADER = "X-CSRF-Token"


def set_auth_cookies(response: Response, *, access_token: str, csrf_token: str, settings: Settings) -> None:
    """Gắn cả hai cookie vào phản hồi; thời hạn cookie bằng thời hạn token."""
    max_age_s = settings.jwt_expire_minutes * 60
    common = {"max_age": max_age_s, "secure": settings.cookie_secure, "samesite": "lax", "path": "/"}
    response.set_cookie(ACCESS_COOKIE, access_token, httponly=True, **common)
    response.set_cookie(CSRF_COOKIE, csrf_token, httponly=False, **common)


def clear_auth_cookies(response: Response) -> None:
    """Xóa cả hai cookie khi đăng xuất."""
    response.delete_cookie(ACCESS_COOKIE, path="/")
    response.delete_cookie(CSRF_COOKIE, path="/")
