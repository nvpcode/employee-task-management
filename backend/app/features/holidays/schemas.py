"""Schema request/response của ngày lễ (docs/spec.md §3.6, §7.1)."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field

# Phạm vi của ngày lễ. MVP chỉ có toàn công ty; chừa chỗ để mở rộng theo chi nhánh/phòng ban (Phase 5).
SCOPE_COMPANY = "company"


class HolidayCreate(BaseModel):
    """Dữ liệu thêm một ngày lễ/ngày nghỉ của công ty."""

    model_config = ConfigDict(str_strip_whitespace=True)

    date: date
    name: str = Field(min_length=1, max_length=120)


class HolidayListQuery(BaseModel):
    """Bộ lọc danh sách ngày lễ."""

    year: int | None = Field(default=None, ge=2000, le=2100)


class HolidayOut(BaseModel):
    """Ngày lễ trả ra API; `date` dạng `YYYY-MM-DD`."""

    id: str
    date: str
    name: str
    scope: str
    created_at: datetime
