"""Dựng document nhân viên mới với đầy đủ giá trị mặc định; dùng chung cho API tạo nhân viên và script seed."""

from datetime import datetime
from typing import Any

from bson import ObjectId

from app.core.roles import Role
from app.features.employees.schemas import EmploymentStatus


def new_employee_document(
    *,
    employee_code: str,
    full_name: str,
    email: str,
    password_hash: str,
    role: Role,
    now: datetime,
    department_id: ObjectId | None = None,
    manager_id: ObjectId | None = None,
    schedule_id: ObjectId | None = None,
    position: str | None = None,
    hire_date: str | None = None,
    must_change_password: bool = True,
) -> dict[str, Any]:
    """Tạo document `employees` mới. `hire_date` là chuỗi `YYYY-MM-DD`; email phải được chuẩn hóa chữ thường từ trước."""
    return {
        "employee_code": employee_code,
        "full_name": full_name,
        "email": email,
        "password_hash": password_hash,
        "role": role.value,
        "must_change_password": must_change_password,  # nhân viên mới bắt buộc đổi mật khẩu lần đầu
        "department_id": department_id,
        "manager_id": manager_id,
        "schedule_id": schedule_id,  # None = dùng lịch làm việc mặc định
        "position": position,
        "hire_date": hire_date,
        "status": EmploymentStatus.ACTIVE.value,
        "token_version": 0,  # tăng khi đổi mật khẩu để thu hồi các phiên cũ
        "failed_login_attempts": 0,
        "locked_until": None,
        "created_at": now,
        "updated_at": now,
    }
