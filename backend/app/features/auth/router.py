"""Endpoint HTTP xác thực (docs/spec.md §8): `/api/v1/auth/*`. Chỉ nhận/trả dữ liệu và đặt cookie."""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Depends, Request, Response, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.core.errors import not_found
from app.core.principal import AuthUser
from app.core.security import generate_csrf_token
from app.db.client import get_db
from app.features.auth.cookies import clear_auth_cookies, set_auth_cookies
from app.features.auth.deps import (
    get_auth_service,
    get_current_user,
    get_password_reset_service,
    get_reset_email_sender,
)
from app.features.auth.mappers import to_me_out
from app.features.auth.password_reset_service import FORGOT_PASSWORD_MESSAGE, PasswordResetService
from app.features.auth.rate_limits import (
    change_password_limit,
    forgot_password_email_limit,
    forgot_password_ip_limit,
    login_email_limit,
    login_ip_limit,
    reset_password_ip_limit,
    reset_password_verify_ip_limit,
)
from app.features.auth.reset_email import ResetEmailSender
from app.features.auth.schemas import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    MeOut,
    MessageOut,
    ResetPasswordRequest,
    VerifyResetTokenOut,
    VerifyResetTokenRequest,
)
from app.features.auth.service import AuthService
from app.features.employees.repository import EmployeeRepository
from app.shared.object_id import parse_object_id

router = APIRouter(prefix="/auth", tags=["auth"])

Service = Annotated[AuthService, Depends(get_auth_service)]
AppSettings = Annotated[Settings, Depends(get_settings)]
CurrentUser = Annotated[AuthUser, Depends(get_current_user)]
ResetService = Annotated[PasswordResetService, Depends(get_password_reset_service)]
EmailSender = Annotated[ResetEmailSender, Depends(get_reset_email_sender)]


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


@router.post(
    "/forgot-password",
    response_model=MessageOut,
    status_code=status.HTTP_202_ACCEPTED,
    dependencies=[Depends(forgot_password_ip_limit), Depends(forgot_password_email_limit)],
)
async def forgot_password(
    body: ForgotPasswordRequest,
    background: BackgroundTasks,
    service: ResetService,
    settings: AppSettings,
    send_reset_email: EmailSender,
) -> MessageOut:
    """Yêu cầu liên kết đặt lại mật khẩu. LUÔN trả cùng một phản hồi 202 để không lộ email có tồn tại hay không.

    Email gửi ở tác vụ nền (không chờ SMTP trong request) nên thời gian phản hồi không phụ thuộc việc có gửi hay không.
    """
    pending = await service.request_reset(body.email)
    if pending is not None:
        background.add_task(send_reset_email, settings, pending)
    return MessageOut(message=FORGOT_PASSWORD_MESSAGE)


@router.post(
    "/reset-password/verify",
    response_model=VerifyResetTokenOut,
    dependencies=[Depends(reset_password_verify_ip_limit)],
)
async def verify_reset_token(body: VerifyResetTokenRequest, service: ResetService) -> VerifyResetTokenOut:
    """Kiểm tra liên kết đặt lại khi mở trang, không tiêu thụ token.

    Luôn trả 200 với `valid` true/false (không dùng mã lỗi, không nêu lý do) để không phân biệt các kiểu token hỏng.
    """
    return VerifyResetTokenOut(valid=await service.is_token_usable(body.token))


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(reset_password_ip_limit)])
async def reset_password(body: ResetPasswordRequest, service: ResetService) -> None:
    """Đặt mật khẩu mới bằng token trong email. Không đăng nhập hộ: người dùng phải đăng nhập lại với mật khẩu mới."""
    await service.reset_password(body.token, body.new_password)
