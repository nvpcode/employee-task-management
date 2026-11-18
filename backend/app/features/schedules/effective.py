"""Lịch làm việc hiệu lực của từng nhân viên (docs/spec.md §3.6).

Thứ tự ưu tiên: lịch riêng của nhân viên (đang hoạt động) → lịch mặc định trong DB → cấu hình dự phòng từ biến môi trường.
Nhờ lớp dự phòng cuối, hệ thống vẫn chạy đúng ngay cả khi chưa seed lịch nào.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import time
from typing import Any

from bson import ObjectId

from app.core.business_time import parse_hhmm
from app.core.config import Settings
from app.features.schedules.repository import ScheduleRepository


@dataclass(frozen=True)
class EffectiveSchedule:
    """Lịch dùng để tính nghĩa vụ và hạn check-in của một nhân viên."""

    timezone: str
    weekdays: frozenset[int]  # ISO: 1 = Thứ Hai ... 7 = Chủ Nhật
    deadline: time  # giờ hết hạn xác nhận theo `timezone`
    schedule_id: str | None  # None nghĩa là đang dùng cấu hình dự phòng, không có lịch nào trong DB

    @classmethod
    def from_document(cls, doc: dict[str, Any]) -> "EffectiveSchedule":
        return cls(
            timezone=doc["timezone"],
            weekdays=frozenset(doc["weekdays"]),
            deadline=parse_hhmm(doc["checkin_deadline"]),
            schedule_id=str(doc["_id"]),
        )

    @classmethod
    def from_settings(cls, settings: Settings) -> "EffectiveSchedule":
        """Lịch dự phòng từ `APP_TIMEZONE`, `CHECKIN_DEADLINE`, `DEFAULT_WORKDAYS`."""
        workdays = frozenset(int(part) for part in settings.default_workdays.split(",") if part.strip())
        return cls(
            timezone=settings.app_timezone,
            weekdays=workdays,
            deadline=parse_hhmm(settings.checkin_deadline),
            schedule_id=None,
        )


def pick_schedule(
    employee: dict[str, Any],
    own_by_id: dict[ObjectId, dict[str, Any]],
    default: EffectiveSchedule,
) -> EffectiveSchedule:
    """Chọn lịch cho một nhân viên: lịch riêng nếu còn hoạt động, ngược lại dùng `default`. Hàm thuần để dễ test."""
    schedule_id = employee.get("schedule_id")
    own = own_by_id.get(schedule_id) if schedule_id else None
    if own is not None and own.get("is_active", False):
        return EffectiveSchedule.from_document(own)
    return default


class ScheduleResolver:
    """Tra lịch hiệu lực cho nhiều nhân viên bằng số truy vấn cố định (không phụ thuộc số nhân viên)."""

    def __init__(self, repository: ScheduleRepository, settings: Settings) -> None:
        self._repository = repository
        self._settings = settings

    async def default_schedule(self) -> EffectiveSchedule:
        doc = await self._repository.get_default()
        return EffectiveSchedule.from_document(doc) if doc else EffectiveSchedule.from_settings(self._settings)

    async def for_employees(self, employees: Iterable[dict[str, Any]]) -> dict[ObjectId, EffectiveSchedule]:
        """Trả `{employee_id: lịch hiệu lực}`. Tối đa hai truy vấn: lịch mặc định và các lịch riêng được tham chiếu."""
        people = list(employees)
        default = await self.default_schedule()
        own_ids = {person["schedule_id"] for person in people if person.get("schedule_id")}
        own_by_id = {doc["_id"]: doc for doc in await self._repository.get_many(own_ids)}
        return {person["_id"]: pick_schedule(person, own_by_id, default) for person in people}
