"""Danh tính người đang gọi API, dựng từ phiên đăng nhập; truyền xuống tầng service để kiểm tra quyền/phạm vi."""

from dataclasses import dataclass

from app.core.roles import Role


@dataclass(frozen=True)
class AuthUser:
    """Người dùng đã xác thực của request hiện tại (bất biến, không chứa mật khẩu/hash)."""

    id: str  # `employees._id` dạng chuỗi
    role: Role
    full_name: str
    email: str
    department_id: str | None
    must_change_password: bool  # true ⇒ chỉ được đổi mật khẩu/đăng xuất cho tới khi đổi xong
