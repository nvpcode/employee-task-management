"""Chính sách mật khẩu (docs/spec.md §3.1): tối thiểu 10 ký tự, có chữ và số, không thuộc danh sách phổ biến.

Đặt ở `core` vì cả tạo nhân viên lẫn đổi mật khẩu đều dùng; hàm thuần, không I/O.
"""

from app.core.errors import validation_error

MIN_PASSWORD_LENGTH = 10  # số ký tự tối thiểu

# Danh sách rút gọn các mật khẩu quá phổ biến (so khớp chữ thường). Có thể thay bằng file lớn hơn sau.
_COMMON_PASSWORDS = frozenset(
    {
        "1234567890",
        "0123456789",
        "password12",
        "password123",
        "qwerty12345",
        "qwertyuiop1",
        "abc1234567",
        "iloveyou123",
        "admin12345",
        "matkhau123",
        "welcome123",
    }
)


def find_password_problem(password: str) -> str | None:
    """Trả về lý do mật khẩu không đạt (tiếng Việt) hoặc None nếu hợp lệ."""
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Mật khẩu phải có ít nhất {MIN_PASSWORD_LENGTH} ký tự."
    if not any(ch.isalpha() for ch in password) or not any(ch.isdigit() for ch in password):
        return "Mật khẩu phải gồm cả chữ và số."
    if password.lower() in _COMMON_PASSWORDS:
        return "Mật khẩu quá phổ biến, vui lòng chọn mật khẩu khác."
    return None


def validate_password_policy(password: str, field: str = "password") -> None:
    """Ném lỗi 422 `VALIDATION_ERROR` nếu mật khẩu không đạt chính sách."""
    problem = find_password_problem(password)
    if problem is not None:
        raise validation_error(problem, {"field": field})
