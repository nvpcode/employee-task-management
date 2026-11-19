"""Dependency xác thực/phân quyền dùng cho mọi router (docs/spec.md §2, §3.1).

- `get_current_user`: người dùng từ cookie phiên, chấp nhận cả khi đang buộc đổi mật khẩu.
- `get_active_user`: như trên nhưng chặn nếu chưa đổi mật khẩu tạm; dùng cho mọi endpoint nghiệp vụ.
- `require_roles(...)`: thêm kiểm tra vai trò thô; phạm vi chi tiết do service đảm nhận.
"""

from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from bson import ObjectId
from fastapi import Depends, Request
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.core.errors import forbidden_role, password_change_required, unauthenticated
from app.core.principal import AuthUser
from app.core.roles import Role
from app.core.security import decode_access_token
from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.auth.cookies import ACCESS_COOKIE
from app.features.auth.login_log_repository import LoginLogRepository
from app.features.auth.mappers import to_auth_user
from app.features.auth.password_reset_repository import PasswordResetRepository
from app.features.auth.password_reset_service import PasswordResetService
from app.features.auth.reset_email import ResetEmailSender, deliver_reset_email
from app.features.auth.service import AuthService
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus

Db = Annotated[AsyncDatabase, Depends(get_db)]
AppSettings = Annotated[Settings, Depends(get_settings)]


async def get_current_user(request: Request, db: Db, settings: AppSettings) -> AuthUser:
    """Xác thực cookie phiên và nạp tài khoản.

    Lỗi `UNAUTHENTICATED` khi: thiếu/sai/hết hạn token, tài khoản không còn, đã vô hiệu hóa,
    hoặc `token_version` không khớp (mật khẩu đã đổi sau khi phát hành token).
    """
    token = request.cookies.get(ACCESS_COOKIE)
    payload = decode_access_token(token, settings.jwt_secret) if token else None
    if payload is None or not ObjectId.is_valid(payload.subject):
        raise unauthenticated()

    employee = await EmployeeRepository(db).get_by_id(ObjectId(payload.subject))
    if (
        employee is None
        or employee["status"] != EmploymentStatus.ACTIVE.value
        or int(employee.get("token_version", 0)) != payload.token_version
    ):
        raise unauthenticated()
    return to_auth_user(employee)


async def get_active_user(user: Annotated[AuthUser, Depends(get_current_user)]) -> AuthUser:
    """Như `get_current_user` nhưng từ chối khi còn phải đổi mật khẩu tạm (`PASSWORD_CHANGE_REQUIRED`)."""
    if user.must_change_password:
        raise password_change_required()
    return user


def require_roles(*roles: Role) -> Callable[..., Coroutine[Any, Any, AuthUser]]:
    """Tạo dependency chỉ cho phép các vai trò được liệt kê (nếu không: `FORBIDDEN_ROLE`)."""
    allowed = frozenset(roles)

    async def checker(user: Annotated[AuthUser, Depends(get_active_user)]) -> AuthUser:
        if user.role not in allowed:
            raise forbidden_role()
        return user

    return checker


def get_auth_service(db: Db, settings: AppSettings) -> AuthService:
    """Ghép `AuthService` với các repository dùng cùng một database."""
    return AuthService(EmployeeRepository(db), LoginLogRepository(db), AuditLogger(db), settings)


def get_password_reset_service(db: Db, settings: AppSettings) -> PasswordResetService:
    """Ghép `PasswordResetService` với các repository dùng cùng một database."""
    return PasswordResetService(EmployeeRepository(db), PasswordResetRepository(db), AuditLogger(db), settings)


def get_reset_email_sender() -> ResetEmailSender:
    """Hàm gửi email đặt lại mật khẩu; tách thành dependency để test thay bằng bản giả (không gửi SMTP thật)."""
    return deliver_reset_email
