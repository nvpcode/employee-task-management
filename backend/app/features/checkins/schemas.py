"""Schema request/response của Daily Check-in (docs/spec.md §3.5, §8.1, §10)."""

from datetime import date, datetime
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field

from app.features.tasks.schemas import TaskOut
from app.shared.types import ObjectIdStr

# Ca làm việc mặc định. MVP chỉ có một ca/ngày; giá trị cố định để unique index hoạt động nhất quán (spec §7.1).
DEFAULT_SHIFT_ID = "default"


class CheckinStatus(StrEnum):
    """Trạng thái check-in của một nhân viên trong một ngày. Chỉ `on_time`/`late` được lưu thành document."""

    NOT_CHECKED_IN = "not_checked_in"
    ON_TIME = "on_time"
    LATE = "late"
    EXEMPT = "exempt"


class ExemptReason(StrEnum):
    """Lý do được miễn check-in, hiển thị cho báo cáo và cho nhân viên."""

    INACTIVE = "inactive"  # tài khoản đã vô hiệu hóa
    HOLIDAY = "holiday"  # ngày lễ của công ty
    NOT_WORKING_DAY = "not_working_day"  # không phải ngày làm việc theo lịch
    LEAVE = "leave"  # nghỉ phép đã duyệt phủ mốc hạn (cả ngày hoặc buổi sáng)


class ConfirmRequest(BaseModel):
    """Yêu cầu xác nhận. Server lấy nhân viên từ phiên đăng nhập, KHÔNG nhận `employee_id` từ client (spec §8.1)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    note: str | None = Field(default=None, max_length=500)


class ConfirmResponse(BaseModel):
    """Kết quả xác nhận; gọi lại cùng ngày trả `already_confirmed = true` và giữ nguyên `confirmed_at` đầu tiên."""

    business_date: str
    status: CheckinStatus
    confirmed_at: datetime
    deadline_at: datetime
    already_confirmed: bool


class TodayOut(BaseModel):
    """Trang "Công việc hôm nay": trạng thái check-in, hạn xác nhận và các task đang có hiệu lực."""

    business_date: str
    timezone: str
    now: datetime  # giờ máy chủ (UTC); giao diện dùng để đếm ngược, không dùng để quyết định đúng/trễ
    deadline_at: datetime
    status: CheckinStatus
    exempt_reason: ExemptReason | None
    is_overdue: bool  # chưa xác nhận và đã quá hạn
    confirmed_at: datetime | None
    note: str | None
    tasks: list[TaskOut]


class SnapshotChecklistItem(BaseModel):
    title: str
    done: bool


class SnapshotTask(BaseModel):
    """Task tại thời điểm xác nhận (không đổi khi task bị sửa về sau)."""

    task_id: str
    title: str
    status: str
    priority: str
    due_date: str | None
    checklist: list[SnapshotChecklistItem]


class CheckinOut(BaseModel):
    """Một bản ghi xác nhận trong lịch sử."""

    id: str
    employee_id: str
    employee_name: str | None
    business_date: str
    status: CheckinStatus
    confirmed_at: datetime
    deadline_at: datetime
    note: str | None
    tasks: list[SnapshotTask]


class HistoryQuery(BaseModel):
    """Bộ lọc lịch sử xác nhận; bỏ trống `employee_id` là xem theo toàn bộ phạm vi quyền của mình."""

    employee_id: ObjectIdStr | None = None
    from_date: date | None = None
    to_date: date | None = None


class TeamStatusQuery(BaseModel):
    """Bộ lọc danh sách trạng thái cả nhóm theo ngày (mặc định hôm nay)."""

    business_date: date | None = None
    department_id: ObjectIdStr | None = None
    status: CheckinStatus | None = None
    q: str | None = Field(default=None, max_length=100)


class TeamStatusItem(BaseModel):
    employee_id: str
    employee_code: str
    full_name: str
    department_id: str | None
    status: CheckinStatus
    exempt_reason: ExemptReason | None
    is_overdue: bool
    confirmed_at: datetime | None
    deadline_at: datetime


class StatusSummary(BaseModel):
    """Tổng hợp theo trạng thái (tính trên toàn bộ nhóm, không phụ thuộc bộ lọc trạng thái)."""

    total: int
    not_checked_in: int
    on_time: int
    late: int
    exempt: int
    required: int  # số người có nghĩa vụ check-in = total - exempt
    on_time_rate: float | None  # on_time / required (spec §10.1), None khi không ai có nghĩa vụ


class TeamStatusOut(BaseModel):
    """Danh sách trạng thái cả nhóm + tổng hợp, có phân trang."""

    business_date: str
    summary: StatusSummary
    items: list[TeamStatusItem]
    page: int
    limit: int
    total: int  # số dòng khớp bộ lọc (khác `summary.total`)
