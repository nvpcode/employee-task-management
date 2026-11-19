"""Schema xem audit log và log đăng nhập (bộ lọc query và dữ liệu trả ra)."""

from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, Field

from app.shared.types import ObjectIdStr


class AuditLogFilter(BaseModel):
    """Bộ lọc nhật ký thay đổi; ngày là ngày nghiệp vụ, tính trọn cả ngày kết thúc."""

    actor_id: ObjectIdStr | None = None
    action: str | None = Field(None, max_length=64)
    resource: str | None = Field(None, max_length=64)
    resource_id: str | None = Field(None, max_length=64)
    from_date: date | None = None
    to_date: date | None = None


class AuditLogOut(BaseModel):
    """Một dòng nhật ký thay đổi; `changes` dạng `{trường: {from, to}}` và đã che trường nhạy cảm."""

    id: str
    created_at: datetime
    actor_id: str | None
    actor_name: str | None  # None khi thao tác do hệ thống/seed hoặc tài khoản không còn
    action: str
    action_label: str
    resource: str
    resource_id: str | None
    resource_name: str | None  # tên hiện tại của đối tượng nếu tra được (đối tượng đã xóa thì None)
    changes: dict[str, Any]


class ActionOption(BaseModel):
    """Một lựa chọn trong ô lọc hành động."""

    code: str
    label: str


class LoginLogFilter(BaseModel):
    """Bộ lọc nhật ký đăng nhập; `email` khớp một phần, không phân biệt hoa thường."""

    email: str | None = Field(None, max_length=254)
    user_id: ObjectIdStr | None = None
    success: bool | None = None
    from_date: date | None = None
    to_date: date | None = None


class LoginLogOut(BaseModel):
    """Một lần thử đăng nhập."""

    id: str
    logged_in_at: datetime
    email: str
    user_id: str | None
    user_name: str | None
    success: bool
    reason: str  # ok | unknown_email | inactive | bad_password | locked
    ip: str | None
    user_agent: str | None
