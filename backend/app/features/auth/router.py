"""Endpoint HTTP xác thực (docs/spec.md §8): `/api/v1/auth/*`. Chỉ nhận/trả dữ liệu và đặt cookie."""

from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.core.errors import not_found
from app.core.principal import AuthUser
from app.core.security import generate_csrf_token
from app.db.client import get_db
from app.features.auth.cookies import clear_auth_cookies, set_auth_cookies
from app.features.auth.deps import get_auth_service, get_current_user
from app.features.auth.mappers import to_me_out
from app.features.auth.rate_limits import change_password_limit, login_email_limit, login_ip_limit
from app.features.auth.schemas import ChangePasswordRequest, LoginRequest, MeOut
from app.features.auth.service import AuthService
from app.features.employees.repository import EmployeeRepository
from app.shared.object_id import parse_object_id

router = APIRouter(prefix="/auth", tags=["auth"])

Service = Annotated[AuthService, Depends(get_auth_service)]
AppSettings = Annotated[Settings, Depends(get_settings)]
CurrentUser = Annotated[AuthUser, Depends(get_current_user)]


@router.post("/login", response_model=MeOut, dependencies=[Depends(login_ip_limit), Depends(login_email_limit)])
async def login(
    body: LoginRequest, request: Request, response: Response, service: Service, settings: AppSettings
) -> MeOut:
    """Đăng nhập; thành công thì đặt cookie phiên (HttpOnly) và cookie CSRF."""
    employee, token = await service.login(
        body.email,
        body.password,
        ip=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    set_auth_cookies(response, access_token=token, csrf_token=generate_csrf_token(), settings=settings)
    return to_me_out(employee)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, _: CurrentUser) -> None:
    """Đăng xuất bằng cách xóa cookie. Token đã phát hành chỉ hết hiệu lực khi hết hạn hoặc khi đổi mật khẩu."""
    clear_auth_cookies(response)


@router.get("/me", response_model=MeOut)
async def me(user: CurrentUser, db: Annotated[AsyncDatabase, Depends(get_db)]) -> MeOut:
    """Thông tin phiên hiện tại (frontend dùng để biết vai trò và cờ buộc đổi mật khẩu)."""
    employee = await EmployeeRepository(db).get_by_id(parse_object_id(user.id, "Tài khoản"))
    if employee is None:
        raise not_found("Tài khoản")
    return to_me_out(employee)


@router.post("/change-password", response_model=MeOut, dependencies=[Depends(change_password_limit)])
async def change_password(
    body: ChangePasswordRequest,
    response: Response,
    user: CurrentUser,
    service: Service,
    settings: AppSettings,
) -> MeOut:
    """Đổi mật khẩu của chính mình; phát hành lại cookie vì các phiên cũ bị thu hồi."""
    employee, token = await service.change_password(user, body.current_password, body.new_password)
    set_auth_cookies(response, access_token=token, csrf_token=generate_csrf_token(), settings=settings)
    return to_me_out(employee)
