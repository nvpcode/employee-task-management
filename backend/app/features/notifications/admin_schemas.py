"""Schema request/response của API quản trị thông báo (docs/spec.md §3.7, §8, §10.1, §10.3)."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.core.business_time import parse_hhmm
from app.features.notifications.schemas import LogStatus, RecipientPolicy
from app.shared.types import ObjectIdStr

MAX_RANGE_DAYS = 366  # chặn khoảng ngày quá dài làm truy vấn quét cả collection


class StatusFilter(StrEnum):
    """Giá trị lọc trạng thái: các trạng thái thật, cộng nhóm `waiting` (đang chờ gửi hoặc chờ thử lại)."""

    PENDING = LogStatus.PENDING.value
    SENDING = LogStatus.SENDING.value
    RETRYING = LogStatus.RETRYING.value
    SENT = LogStatus.SENT.value
    CANCELLED = LogStatus.CANCELLED.value
    FAILED = LogStatus.FAILED.value
    WAITING = "waiting"


def _check_range(from_date: date | None, to_date: date | None) -> None:
    """Khoảng ngày hợp lệ: không đảo ngược và không quá `MAX_RANGE_DAYS`."""
    if from_date and to_date:
        if to_date < from_date:
            raise ValueError("Ngày kết thúc không được trước ngày bắt đầu.")
        if (to_date - from_date).days >= MAX_RANGE_DAYS:
            raise ValueError(f"Khoảng ngày tối đa {MAX_RANGE_DAYS} ngày.")


class NotificationListQuery(BaseModel):
    """Bộ lọc nhật ký gửi; `from_date`/`to_date` áp lên `business_date` (ngày nghiệp vụ được nhắc)."""

    status: StatusFilter | None = None
    employee_id: ObjectIdStr | None = None
    from_date: date | None = None
    to_date: date | None = None

    @model_validator(mode="after")
    def _validate_range(self) -> "NotificationListQuery":
        _check_range(self.from_date, self.to_date)
        return self


class NotificationSummaryQuery(BaseModel):
    """Khoảng ngày cần đếm; bỏ trống một đầu nghĩa là không giới hạn đầu đó."""

    from_date: date | None = None
    to_date: date | None = None

    @model_validator(mode="after")
    def _validate_range(self) -> "NotificationSummaryQuery":
        _check_range(self.from_date, self.to_date)
        return self


class PersonRef(BaseModel):
    """Một nhân viên được nhắc tới trong thông báo."""

    id: str
    name: str | None  # None nếu hồ sơ không còn


class NotificationOut(BaseModel):
    """Một dòng nhật ký gửi."""

    id: str
    rule_code: str
    rule_label: str
    level: int
    business_date: str
    status: LogStatus
    recipient_id: str
    recipient_name: str | None
    recipient_email: str
    employees: list[PersonRef]  # người được nhắc tới (rút gọn ở `MAX_PEOPLE_SHOWN` người đầu)
    employee_count: int
    attempts: int
    error_message: str | None  # lý do lỗi/hủy dạng dễ hiểu, không chứa thông tin kỹ thuật nhạy cảm
    technical_detail: str | None  # thông điệp lỗi gốc rút gọn; CHỈ trả cho ADMIN
    sent_at: datetime | None
    provider_message_id: str | None
    next_retry_at: datetime | None
    created_at: datetime
    updated_at: datetime
    can_retry: bool  # thông báo đang `failed` và người gọi là ADMIN


class NotificationSummaryOut(BaseModel):
    """Đếm theo trạng thái cho báo cáo reminder (docs/spec.md §10.1, §10.3)."""

    total: int
    sent: int
    failed: int
    cancelled: int
    waiting: int  # pending + sending + retrying
    needs_manual: int  # thất bại hẳn, cần Admin xử lý (gửi lại hoặc sửa cấu hình/email người nhận)


class RuleOut(BaseModel):
    """Quy tắc nhắc, chỉ phần Admin được thấy/đổi."""

    code: str
    label: str
    description: str
    enabled: bool
    time: str  # HH:MM theo múi giờ lịch của từng nhân viên
    level: int
    recipient_policy: RecipientPolicy
    updated_at: datetime | None


class RuleUpdate(BaseModel):
    """Chỉ cho đổi `enabled` và `time`. `extra=forbid` để mã, mức, chính sách người nhận bị từ chối (422) thay vì bị bỏ qua lặng lẽ."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    enabled: bool | None = None
    time: str | None = Field(default=None, max_length=5)

    @field_validator("time")
    @classmethod
    def _validate_time(cls, value: str | None) -> str | None:
        """Giờ `HH:MM` hợp lệ; chuẩn hóa thành 2 chữ số (`9:05` thành `09:05`) để lưu thống nhất."""
        if value is None:
            return None
        try:
            return parse_hhmm(value).strftime("%H:%M")
        except ValueError as exc:
            raise ValueError("Giờ phải có dạng HH:MM (24 giờ), ví dụ 09:05.") from exc

    @model_validator(mode="after")
    def _require_a_change(self) -> "RuleUpdate":
        if self.enabled is None and self.time is None:
            raise ValueError("Cần gửi ít nhất một trường để đổi: enabled hoặc time.")
        return self
