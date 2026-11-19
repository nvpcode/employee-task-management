"""Schema request/response của xác thực."""

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.roles import Role


class LoginRequest(BaseModel):
    """Đăng nhập bằng email công ty + mật khẩu. Email chỉ được chuẩn hóa ở service (không lộ định dạng qua 422)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordRequest(BaseModel):
    """Đổi mật khẩu; chính sách độ mạnh kiểm tra ở service."""

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=1, max_length=128)

    @model_validator(mode="after")
    def _new_differs_from_current(self) -> "ChangePasswordRequest":
        """Mật khẩu mới phải khác mật khẩu hiện tại."""
        if self.new_password == self.current_password:
            raise ValueError("Mật khẩu mới phải khác mật khẩu hiện tại.")
        return self


class MeOut(BaseModel):
    """Thông tin phiên của người đang đăng nhập."""

    id: str
    employee_code: str
    full_name: str
    email: str
    role: Role
    department_id: str | None
    must_change_password: bool


class ForgotPasswordRequest(BaseModel):
    """Yêu cầu gửi liên kết đặt lại mật khẩu. Không dùng `EmailStr` để định dạng sai cũng nhận cùng phản hồi chung."""

    model_config = ConfigDict(str_strip_whitespace=True)

    email: str = Field(min_length=1, max_length=254)


class ResetPasswordRequest(BaseModel):
    """Đặt mật khẩu mới bằng token từ email. Chính sách mật khẩu kiểm tra ở service; token chỉ giới hạn độ dài."""

    model_config = ConfigDict(str_strip_whitespace=True)

    token: str = Field(min_length=1, max_length=256)
    new_password: str = Field(min_length=1, max_length=128)


class VerifyResetTokenRequest(BaseModel):
    """Kiểm tra liên kết đặt lại khi mở trang. Cùng giới hạn độ dài token với `ResetPasswordRequest`."""

    model_config = ConfigDict(str_strip_whitespace=True)

    token: str = Field(min_length=1, max_length=256)


class VerifyResetTokenOut(BaseModel):
    """Chỉ cho biết token còn dùng được hay không; cố ý không kèm lý do (sai, hết hạn hay đã dùng)."""

    valid: bool


class MessageOut(BaseModel):
    """Phản hồi chỉ có một thông điệp (dùng cho luồng quên mật khẩu)."""

    message: str
