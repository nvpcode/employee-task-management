"""Schema request/response của phòng ban (docs/spec.md §3.3, §7.1)."""

from datetime import datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

from app.shared.types import ObjectIdStr

# Mã phòng ban: chữ in hoa, số, gạch ngang/dưới, 2-20 ký tự; tự chuyển thành chữ hoa trước khi kiểm tra.
DepartmentCode = Annotated[
    str,
    AfterValidator(str.upper),
    Field(min_length=2, max_length=20, pattern=r"^[A-Za-z0-9_-]+$"),
]


class DepartmentCreate(BaseModel):
    """Dữ liệu tạo phòng ban."""

    model_config = ConfigDict(str_strip_whitespace=True)

    code: DepartmentCode
    name: str = Field(min_length=1, max_length=120)
    manager_id: ObjectIdStr | None = None


class DepartmentUpdate(BaseModel):
    """Cập nhật một phần; không cho đổi `code`. `is_active=false` là lưu trữ/ẩn phòng ban (thay cho xóa)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=120)
    manager_id: ObjectIdStr | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def _reject_explicit_null(self) -> "DepartmentUpdate":
        """`name` và `is_active` có thể bỏ qua (không đổi) nhưng không được gửi `null`."""
        for name in ("name", "is_active"):
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"Trường {name} không được để trống.")
        return self


class DepartmentListQuery(BaseModel):
    """Bộ lọc danh sách phòng ban."""

    is_active: bool | None = None
    q: str | None = Field(default=None, max_length=100)  # tìm theo mã hoặc tên


class DepartmentOut(BaseModel):
    """Phòng ban trả ra API."""

    id: str
    code: str
    name: str
    manager_id: str | None
    is_active: bool
    created_at: datetime
    updated_at: datetime
