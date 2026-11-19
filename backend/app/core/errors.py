"""Lỗi nghiệp vụ và định dạng phản hồi lỗi thống nhất `{code, message, details}` (docs/spec.md §8.2).

Cách dùng: `raise not_found("Nhân viên")` ở bất kỳ tầng nào; handler ở cuối file chuyển thành JSON.
"""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Lỗi nghiệp vụ có mã HTTP và mã lỗi ổn định để frontend/test bám vào."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        details: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.details = details or {}
        self.headers = headers  # header phản hồi kèm theo (ví dụ `Retry-After` của 429)


def unauthenticated(message: str = "Bạn chưa đăng nhập hoặc phiên đã hết hạn.") -> AppError:
    return AppError(401, "UNAUTHENTICATED", message)


def invalid_credentials() -> AppError:
    """Dùng chung cho sai email/mật khẩu/tài khoản bị vô hiệu hóa, để không lộ tài khoản có tồn tại hay không."""
    return AppError(401, "INVALID_CREDENTIALS", "Email hoặc mật khẩu không đúng.")


def forbidden_role(message: str = "Vai trò của bạn không có quyền thực hiện thao tác này.") -> AppError:
    return AppError(403, "FORBIDDEN_ROLE", message)


def forbidden_scope(message: str = "Bạn không có quyền với dữ liệu này.") -> AppError:
    return AppError(403, "FORBIDDEN_SCOPE", message)


def csrf_failed() -> AppError:
    return AppError(403, "CSRF_FAILED", "Yêu cầu bị từ chối do thiếu hoặc sai mã CSRF.")


def password_change_required() -> AppError:
    return AppError(403, "PASSWORD_CHANGE_REQUIRED", "Bạn cần đổi mật khẩu trước khi tiếp tục.")


def not_found(what: str = "Dữ liệu") -> AppError:
    return AppError(404, "NOT_FOUND", f"{what} không tồn tại.")


def duplicate_unique(field: str, message: str) -> AppError:
    return AppError(409, "DUPLICATE_UNIQUE", message, {"field": field})


def conflict(code: str, message: str) -> AppError:
    return AppError(409, code, message)


def validation_error(message: str, details: dict[str, Any] | None = None) -> AppError:
    return AppError(422, "VALIDATION_ERROR", message, details)


def account_locked(locked_until_iso: str) -> AppError:
    return AppError(
        423,
        "ACCOUNT_LOCKED",
        "Tài khoản tạm thời bị khóa do đăng nhập sai nhiều lần. Vui lòng thử lại sau.",
        {"locked_until": locked_until_iso},
    )


def invalid_reset_token() -> AppError:
    """Token đặt lại mật khẩu sai/hết hạn/đã dùng: một lỗi chung duy nhất để kẻ dò không biết token từng tồn tại hay không."""
    return AppError(
        400,
        "INVALID_RESET_TOKEN",
        "Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn. Vui lòng yêu cầu liên kết mới.",
    )


def rate_limited(retry_after: int) -> AppError:
    """Vượt giới hạn tần suất. Thông báo chung, không nói giới hạn theo IP hay theo tài khoản (không lộ tài khoản có tồn tại)."""
    return AppError(
        429,
        "RATE_LIMITED",
        f"Bạn thao tác quá nhanh. Vui lòng thử lại sau {retry_after} giây.",
        {"retry_after_seconds": retry_after},
        headers={"Retry-After": str(retry_after)},
    )


def _error_body(code: str, message: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
    return {"code": code, "message": message, "details": details or {}}


async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        _error_body(exc.code, exc.message, exc.details), status_code=exc.status_code, headers=exc.headers
    )


async def _handle_validation_error(_: Request, exc: RequestValidationError) -> JSONResponse:
    # Chỉ lấy vị trí + thông điệp: `exc.errors()` có thể chứa đối tượng không serialize được (ctx).
    errors = [
        {"field": ".".join(str(part) for part in err["loc"][1:]), "message": err["msg"]}
        for err in exc.errors()
    ]
    body = _error_body("VALIDATION_ERROR", "Dữ liệu gửi lên không hợp lệ.", {"errors": errors})
    return JSONResponse(body, status_code=422)


# Thông báo tiếng Việt cho các lỗi HTTP do framework tự sinh (đường dẫn sai, sai phương thức).
_HTTP_ERRORS = {
    404: ("NOT_FOUND", "Đường dẫn không tồn tại."),
    405: ("METHOD_NOT_ALLOWED", "Phương thức không được hỗ trợ cho đường dẫn này."),
}


async def _handle_http_exception(_: Request, exc: StarletteHTTPException) -> JSONResponse:
    code, message = _HTTP_ERRORS.get(exc.status_code, ("HTTP_ERROR", "Yêu cầu không hợp lệ."))
    return JSONResponse(_error_body(code, message), status_code=exc.status_code)


async def _handle_unexpected(_: Request, exc: Exception) -> JSONResponse:
    # Không trả chi tiết lỗi nội bộ ra ngoài; chi tiết nằm trong log kèm request_id.
    logger.exception("Lỗi không lường trước: %s", exc)
    return JSONResponse(_error_body("INTERNAL_ERROR", "Đã xảy ra lỗi hệ thống."), status_code=500)


def register_exception_handlers(app: FastAPI) -> None:
    """Gắn các handler lỗi vào app để mọi lỗi đều theo cùng một định dạng."""
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_exception)
    app.add_exception_handler(Exception, _handle_unexpected)
