"""Schema request/response của nhân viên (docs/spec.md §3.2, §7.1)."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.core.roles import Role
from app.shared.types import LowerEmail, ObjectIdStr

# Các trường của EmployeeUpdate không được phép là null khi được gửi lên (xem `_reject_explicit_null`).
_NON_NULLABLE_FIELDS = ("full_name", "email", "role", "status")


class EmploymentStatus(StrEnum):
    """Trạng thái làm việc. `inactive` = nghỉ việc/vô hiệu hóa: không đăng nhập, không nhận email nhắc."""

    ACTIVE = "active"
    INACTIVE = "inactive"


class EmployeeCreate(BaseModel):
    """Dữ liệu tạo nhân viên mới; `password` là mật khẩu tạm, nhân viên phải đổi ở lần đăng nhập đầu."""

    model_config = ConfigDict(str_strip_whitespace=True)

    employee_code: str = Field(min_length=1, max_length=32)
    full_name: str = Field(min_length=1, max_length=120)
    email: LowerEmail
    password: str = Field(min_length=1, max_length=128)  # chính sách mật khẩu kiểm tra ở service
    role: Role = Role.EMPLOYEE
    department_id: ObjectIdStr | None = None
    manager_id: ObjectIdStr | None = None
    schedule_id: ObjectIdStr | None = None  # lịch làm việc riêng; bỏ trống = dùng lịch mặc định
    position: str | None = Field(default=None, max_length=120)  # chức vụ
    hire_date: date | None = None


class EmployeeUpdate(BaseModel):
    """Cập nhật một phần hồ sơ. Chỉ các trường được gửi lên mới đổi; `null` chỉ hợp lệ cho trường tùy chọn."""

    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    email: LowerEmail | None = None
    role: Role | None = None
    department_id: ObjectIdStr | None = None
    manager_id: ObjectIdStr | None = None
    schedule_id: ObjectIdStr | None = None  # null = quay về lịch mặc định
    position: str | None = Field(default=None, max_length=120)
    hire_date: date | None = None
    status: EmploymentStatus | None = None

    @model_validator(mode="after")
    def _reject_explicit_null(self) -> "EmployeeUpdate":
        """Trường bắt buộc có thể bỏ qua (không đổi) nhưng không được gửi `null`, nếu không sẽ ghi null vào DB."""
        for name in _NON_NULLABLE_FIELDS:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"Trường {name} không được để trống.")
        return self


class EmployeeListQuery(BaseModel):
    """Bộ lọc danh sách nhân viên (query string)."""

    department_id: ObjectIdStr | None = None
    manager_id: ObjectIdStr | None = None
    status: EmploymentStatus | None = None
    q: str | None = Field(default=None, max_length=100)  # tìm theo họ tên, email, mã nhân viên


class EmployeeOut(BaseModel):
    """Hồ sơ nhân viên trả ra API (không bao giờ chứa `password_hash`)."""

    id: str
    employee_code: str
    full_name: str
    email: str
    role: Role
    department_id: str | None
    manager_id: str | None
    schedule_id: str | None
    position: str | None
    hire_date: str | None  # YYYY-MM-DD
    status: EmploymentStatus
    must_change_password: bool
    created_at: datetime
    updated_at: datetime
