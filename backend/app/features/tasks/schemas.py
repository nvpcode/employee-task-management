"""Schema request/response của task (docs/spec.md §3.4, §7.1).

Quyết định MVP: hạn và ngày bắt đầu là NGÀY nghiệp vụ (`YYYY-MM-DD`), không kèm giờ, vì check-in hằng ngày chỉ cần biết
task nào còn hiệu lực trong ngày. Hạn theo giờ nằm ngoài phạm vi MVP.
"""

from datetime import date, datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.shared.types import ObjectIdStr

MAX_CHECKLIST_ITEMS = 50  # checklist nhúng trong task nên phải có giới hạn (docs/spec.md §7.4)
MAX_LABELS = 10
Label = Annotated[str, Field(max_length=30)]  # một nhãn tối đa 30 ký tự


class TaskStatus(StrEnum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"
    CANCELLED = "cancelled"


class TaskPriority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


# Trạng thái "còn phải làm": task ở các trạng thái này mới hiện trong Daily Check-in và mới có thể quá hạn.
OPEN_STATUSES = (TaskStatus.TODO, TaskStatus.IN_PROGRESS, TaskStatus.BLOCKED)

# Các trường của TaskUpdate không được là null khi được gửi lên.
_NON_NULLABLE_FIELDS = ("title", "assignee_ids", "priority", "status", "labels")


def _dedupe_ids(values: list[str] | None) -> list[str] | None:
    """Loại id trùng nhưng giữ nguyên thứ tự người dùng nhập."""
    return None if values is None else list(dict.fromkeys(values))


def _clean_labels(values: list[str] | None) -> list[str] | None:
    """Bỏ nhãn rỗng, cắt khoảng trắng, loại trùng (không phân biệt hoa thường)."""
    if values is None:
        return None
    seen: dict[str, str] = {}
    for raw in values:
        label = raw.strip()
        if label and label.lower() not in seen:
            seen[label.lower()] = label
    if len(seen) > MAX_LABELS:
        raise ValueError(f"Tối đa {MAX_LABELS} nhãn.")
    return list(seen.values())


class ChecklistItemIn(BaseModel):
    """Một mục checklist gửi lên. `id` bỏ trống là mục mới (server tự sinh id)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    id: str | None = Field(default=None, min_length=1, max_length=40)
    title: str = Field(min_length=1, max_length=200)
    done: bool = False


class ChecklistItemOut(BaseModel):
    id: str
    title: str
    done: bool


class TaskCreate(BaseModel):
    """Tạo task. Nhân viên thường chỉ tạo được task cho chính mình (bỏ trống `assignee_ids` là giao cho mình)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    assignee_ids: list[ObjectIdStr] = Field(default_factory=list, max_length=20)
    department_id: ObjectIdStr | None = None
    priority: TaskPriority = TaskPriority.MEDIUM
    start_date: date | None = None
    due_date: date | None = None
    labels: list[Label] = Field(default_factory=list, max_length=MAX_LABELS * 2)
    checklist: list[ChecklistItemIn] = Field(default_factory=list, max_length=MAX_CHECKLIST_ITEMS)

    assignees_validator = field_validator("assignee_ids")(_dedupe_ids)
    labels_validator = field_validator("labels")(_clean_labels)

    @model_validator(mode="after")
    def _validate_dates(self) -> "TaskCreate":
        if self.start_date and self.due_date and self.due_date < self.start_date:
            raise ValueError("Hạn hoàn thành không được trước ngày bắt đầu.")
        return self


class TaskUpdate(BaseModel):
    """Cập nhật một phần; chỉ các trường được gửi lên mới đổi. Checklist cập nhật qua endpoint riêng."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=4000)
    assignee_ids: list[ObjectIdStr] | None = Field(default=None, min_length=1, max_length=20)
    department_id: ObjectIdStr | None = None
    priority: TaskPriority | None = None
    status: TaskStatus | None = None
    start_date: date | None = None
    due_date: date | None = None
    labels: list[Label] | None = Field(default=None, max_length=MAX_LABELS * 2)

    assignees_validator = field_validator("assignee_ids")(_dedupe_ids)
    labels_validator = field_validator("labels")(_clean_labels)

    @model_validator(mode="after")
    def _validate(self) -> "TaskUpdate":
        """Trường bắt buộc có thể bỏ qua nhưng không được gửi null; ngày hạn không trước ngày bắt đầu nếu gửi cả hai."""
        for name in _NON_NULLABLE_FIELDS:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"Trường {name} không được để trống.")
        if self.start_date and self.due_date and self.due_date < self.start_date:
            raise ValueError("Hạn hoàn thành không được trước ngày bắt đầu.")
        return self


class ChecklistReplace(BaseModel):
    """Danh sách checklist đầy đủ thay thế danh sách hiện tại (thêm/sửa/xóa/tick trong một lần gửi)."""

    items: list[ChecklistItemIn] = Field(max_length=MAX_CHECKLIST_ITEMS)


class TaskListQuery(BaseModel):
    """Bộ lọc danh sách task (query string)."""

    mine: bool | None = None  # true: chỉ task được giao cho chính người gọi
    assignee_id: ObjectIdStr | None = None
    department_id: ObjectIdStr | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    overdue: bool | None = None  # true: chỉ task còn phải làm và đã quá hạn
    q: str | None = Field(default=None, max_length=100)  # tìm theo tiêu đề


class AssigneeOut(BaseModel):
    id: str
    full_name: str


class TaskOut(BaseModel):
    """Task trả ra API; ngày dạng `YYYY-MM-DD`."""

    id: str
    title: str
    description: str | None
    creator_id: str
    creator_name: str | None
    assignees: list[AssigneeOut]
    department_id: str | None
    priority: TaskPriority
    status: TaskStatus
    start_date: str | None
    due_date: str | None
    is_overdue: bool  # còn phải làm và hạn đã qua so với ngày nghiệp vụ hôm nay
    labels: list[str]
    checklist: list[ChecklistItemOut]
    created_at: datetime
    updated_at: datetime
