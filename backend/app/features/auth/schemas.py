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
