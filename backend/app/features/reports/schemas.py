"""Schema request/response của báo cáo (docs/spec.md §8, §10)."""

from datetime import date, datetime

from pydantic import BaseModel

from app.features.checkins.schemas import CheckinStatus, ExemptReason, StatusSummary
from app.features.tasks.schemas import TaskStatus
from app.shared.types import ObjectIdStr


class CheckinSummaryQuery(BaseModel):
    """Bộ lọc báo cáo check-in. Bỏ trống ngày là hôm nay; `status` chỉ lọc danh sách dòng, không đổi số tổng hợp."""

    from_date: date | None = None
    to_date: date | None = None
    department_id: ObjectIdStr | None = None
    manager_id: ObjectIdStr | None = None
    employee_id: ObjectIdStr | None = None
    status: CheckinStatus | None = None


class DaySummary(BaseModel):
    """Tổng hợp của một ngày trong khoảng được xem."""

    business_date: str
    summary: StatusSummary
    overdue_not_checked_in: int = 0  # phần của `summary.not_checked_in` đã quá hạn (phần còn lại vẫn còn hạn)


class CheckinRow(BaseModel):
    """Một dòng (nhân viên, ngày) cần chú ý: chưa xác nhận hoặc xác nhận trễ."""

    employee_id: str
    employee_code: str
    full_name: str
    department_id: str | None
    department_name: str | None
    business_date: str
    status: CheckinStatus
    exempt_reason: ExemptReason | None
    is_overdue: bool
    confirmed_at: datetime | None
    deadline_at: datetime


class CheckinSummaryOut(BaseModel):
    """Báo cáo check-in theo khoảng ngày.

    `summary` đếm theo LƯỢT-NGÀY (mỗi nhân viên mỗi ngày là một lượt), nên với khoảng nhiều ngày `summary.total` lớn hơn
    `active_employees`. Ngày tương lai không được tính; `to_date` là ngày kết thúc thực tế sau khi cắt tới hôm nay.
    """

    from_date: str
    to_date: str
    active_employees: int  # số nhân viên đang làm việc trong phạm vi được xem
    summary: StatusSummary
    # Phần của `summary.not_checked_in` đã quá hạn. Tách riêng để giao diện chỉ tô màu cảnh báo khi thật sự quá hạn:
    # trước giờ hạn, "chưa xác nhận" là trạng thái bình thường (màu trung tính), không phải lỗi.
    overdue_not_checked_in: int
    days: list[DaySummary]
    items: list[CheckinRow]
    items_total: int  # số dòng khớp bộ lọc trước khi cắt bớt
    items_truncated: bool


class TaskSummaryQuery(BaseModel):
    """Bộ lọc báo cáo task; khoảng ngày áp lên hạn hoàn thành (task không có hạn bị loại khi có lọc ngày)."""

    department_id: ObjectIdStr | None = None
    assignee_id: ObjectIdStr | None = None
    status: TaskStatus | None = None
    due_from: date | None = None
    due_to: date | None = None


class TaskCounts(BaseModel):
    """Số task theo trạng thái. `overdue` là tập con của các trạng thái còn phải làm, không cộng thêm vào `total`."""

    todo: int = 0
    in_progress: int = 0
    blocked: int = 0
    done: int = 0
    cancelled: int = 0
    total: int = 0
    overdue: int = 0


class TaskGroupRow(BaseModel):
    """Phân bổ task của một phòng ban hoặc một người phụ trách. `key` rỗng là nhóm "chưa gán phòng ban"."""

    key: str | None
    name: str
    counts: TaskCounts


class TaskSummaryOut(BaseModel):
    business_date: str  # ngày dùng để xác định "quá hạn" (hôm nay theo lịch mặc định)
    totals: TaskCounts
    by_department: list[TaskGroupRow]
    by_assignee: list[TaskGroupRow]
