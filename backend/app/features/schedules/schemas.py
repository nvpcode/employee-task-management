"""Schema request/response của lịch làm việc (docs/spec.md §3.6, §7.1)."""

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.business_time import get_zone, parse_hhmm

# Thứ trong tuần theo ISO: 1 = Thứ Hai ... 7 = Chủ Nhật.
Weekday = Annotated[int, Field(ge=1, le=7)]

# Các trường của ScheduleUpdate không được là null khi được gửi lên.
_NON_NULLABLE_FIELDS = ("name", "weekdays", "timezone", "checkin_deadline", "is_active", "is_default")


def _normalize_weekdays(values: list[int] | None) -> list[int] | None:
    """Loại trùng và sắp xếp tăng dần để lưu/so sánh nhất quán."""
    return None if values is None else sorted(set(values))


def _validate_timezone(value: str | None) -> str | None:
    if value is not None:
        get_zone(value)  # ném ValueError nếu tên múi giờ sai; Pydantic đổi thành lỗi 422
    return value


def _normalize_deadline(value: str | None) -> str | None:
    """Kiểm tra `HH:MM` và chuẩn hóa về dạng 2 chữ số (`9:5` không hợp lệ, `09:05` hợp lệ)."""
    if value is None:
        return None
    return parse_hhmm(value).strftime("%H:%M")


class ScheduleCreate(BaseModel):
    """Dữ liệu tạo lịch làm việc."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    weekdays: list[Weekday] = Field(min_length=1, max_length=7)
    timezone: str = "Asia/Ho_Chi_Minh"
    checkin_deadline: str = "09:00"  # HH:MM theo `timezone`
    is_default: bool = False

    weekdays_validator = field_validator("weekdays")(_normalize_weekdays)
    timezone_validator = field_validator("timezone")(_validate_timezone)
    deadline_validator = field_validator("checkin_deadline")(_normalize_deadline)


class ScheduleUpdate(BaseModel):
    """Cập nhật một phần; chỉ các trường được gửi lên mới đổi. `is_active=false` là ngừng dùng (không xóa cứng)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=1, max_length=80)
    weekdays: list[Weekday] | None = Field(default=None, min_length=1, max_length=7)
    timezone: str | None = None
    checkin_deadline: str | None = None
    is_active: bool | None = None
    is_default: bool | None = None

    weekdays_validator = field_validator("weekdays")(_normalize_weekdays)
    timezone_validator = field_validator("timezone")(_validate_timezone)
    deadline_validator = field_validator("checkin_deadline")(_normalize_deadline)

    @model_validator(mode="after")
    def _reject_explicit_null(self) -> "ScheduleUpdate":
        for name in _NON_NULLABLE_FIELDS:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"Trường {name} không được để trống.")
        return self


class ScheduleOut(BaseModel):
    """Lịch làm việc trả ra API."""

    id: str
    name: str
    weekdays: list[int]
    timezone: str
    checkin_deadline: str
    is_active: bool
    is_default: bool
    created_at: datetime
    updated_at: datetime
