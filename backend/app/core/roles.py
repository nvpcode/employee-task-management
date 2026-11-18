"""Vai trò người dùng (docs/spec.md §2) và các nhóm vai trò thường dùng."""

from enum import StrEnum


class Role(StrEnum):
    """Vai trò của một tài khoản; giá trị chuỗi được lưu trực tiếp trong `employees.role`."""

    ADMIN = "ADMIN"
    HR = "HR"
    MANAGER = "MANAGER"
    EMPLOYEE = "EMPLOYEE"


# Vai trò được quản lý hồ sơ nhân sự toàn công ty (không bị giới hạn theo nhóm trực thuộc).
HR_ROLES = frozenset({Role.ADMIN, Role.HR})
