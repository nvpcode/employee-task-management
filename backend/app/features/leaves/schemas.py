"""Schema request/response của nghỉ phép (docs/spec.md §3.6, §7.1)."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.shared.types import ObjectIdStr


class DayPart(StrEnum):
    """Phần ngày nghỉ. Nghỉ cả ngày hoặc buổi sáng phủ mốc 09:00 nên được miễn check-in; nghỉ buổi chiều thì không."""

    FULL = "full"
    MORNING = "morning"
    AFTERNOON = "afternoon"


class LeaveType(StrEnum):
    ANNUAL = "annual"  # phép năm
    SICK = "sick"  # nghỉ ốm
    UNPAID = "unpaid"  # nghỉ không lương
    OTHER = "other"


class LeaveStatus(StrEnum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


MAX_LEAVE_DAYS = 366  # chặn khoảng nghỉ vô lý; giới hạn chặt hơn là chính sách của công ty, chưa chốt


class LeaveCreate(BaseModel):
    """Đơn nghỉ phép. `employee_id` bỏ trống là nghỉ cho chính mình; chỉ HR/ADMIN được tạo hộ người khác."""

    model_config = ConfigDict(str_strip_whitespace=True)

    employee_id: ObjectIdStr | None = None
    from_date: date
    to_date: date
    day_part: DayPart = DayPart.FULL
    type: LeaveType = LeaveType.ANNUAL
    reason: str | None = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def _validate_range(self) -> "LeaveCreate":
        """Ngày kết thúc không trước ngày bắt đầu; nghỉ nửa ngày chỉ áp dụng cho đúng một ngày."""
        if self.to_date < self.from_date:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu.")
        if self.day_part != DayPart.FULL and self.from_date != self.to_date:
            raise ValueError("Nghỉ nửa ngày chỉ áp dụng cho một ngày duy nhất.")
        if (self.to_date - self.from_date).days >= MAX_LEAVE_DAYS:
            raise ValueError(f"Một đơn nghỉ tối đa {MAX_LEAVE_DAYS} ngày.")
        return self


class LeavePreviewQuery(BaseModel):
    """Khoảng ngày cần xem trước số ngày làm việc (form xin nghỉ gọi khi người dùng chọn ngày)."""

    from_date: date
    to_date: date
    day_part: DayPart = DayPart.FULL

    @model_validator(mode="after")
    def _validate_range(self) -> "LeavePreviewQuery":
        if self.to_date < self.from_date:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu.")
        if (self.to_date - self.from_date).days >= MAX_LEAVE_DAYS:
            raise ValueError(f"Một đơn nghỉ tối đa {MAX_LEAVE_DAYS} ngày.")
        return self


class SkippedDay(BaseModel):
    """Một ngày trong khoảng nghỉ không tính là ngày làm việc."""

    date: str
    reason: str  # `not_working_day` | `holiday`


class LeavePreviewOut(BaseModel):
    """Số ngày làm việc thực sự bị trừ của một đơn, kèm các ngày được bỏ qua và lý do."""

    working_days: float  # nghỉ nửa ngày tính 0.5
    skipped: list[SkippedDay]


class LeaveDecision(BaseModel):
    """Ghi chú kèm quyết định duyệt/từ chối (tùy chọn)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    note: str | None = Field(default=None, max_length=300)


class LeaveListQuery(BaseModel):
    """Bộ lọc danh sách đơn nghỉ; `from_date`/`to_date` lọc các đơn giao với khoảng ngày này."""

    employee_id: ObjectIdStr | None = None
    status: LeaveStatus | None = None
    from_date: date | None = None
    to_date: date | None = None


class LeaveOut(BaseModel):
    """Đơn nghỉ trả ra API; ngày dạng `YYYY-MM-DD`."""

    id: str
    employee_id: str
    employee_name: str | None  # ghép từ hồ sơ nhân viên để giao diện không phải tra thêm
    from_date: str
    to_date: str
    day_part: DayPart
    type: LeaveType
    reason: str | None
    status: LeaveStatus
    decided_by: str | None
    decided_by_name: str | None
    decided_at: datetime | None
    decision_note: str | None
    cancelled_by_name: str | None  # người hủy (chủ đơn hoặc HR/ADMIN), có khi đơn đã hủy
    cancelled_at: datetime | None
    cancel_note: str | None
    is_past: bool  # toàn bộ khoảng nghỉ đã qua so với ngày nghiệp vụ hôm nay (đơn chờ duyệt mà đã qua cần xử lý gấp)
    created_at: datetime
    updated_at: datetime
