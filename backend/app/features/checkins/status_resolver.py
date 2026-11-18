"""Suy ra trạng thái check-in cho nhiều nhân viên trong một ngày (docs/spec.md §7.4).

Gom dữ liệu bằng số truy vấn cố định (bản ghi check-in, nghỉ phép đã duyệt, ngày lễ, lịch làm việc) rồi gọi hàm thuần
`rules.resolve_status` cho từng người. Báo cáo "chưa check-in" PHẢI đi qua đây: người chưa thao tác chưa có document nào,
nên không thể chỉ truy vấn bản ghi `status = not_checked_in`.
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any

from bson import ObjectId

from app.core.business_time import deadline_at_utc, to_business_date
from app.features.checkins.repository import CheckinRepository
from app.features.checkins.rules import Resolution, StatusInputs, resolve_status
from app.features.employees.schemas import EmploymentStatus
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.repository import LeaveRepository
from app.features.leaves.schemas import DayPart
from app.features.schedules.effective import EffectiveSchedule, ScheduleResolver


@dataclass(frozen=True)
class ResolvedStatus:
    """Trạng thái của một nhân viên trong một ngày, kèm dữ liệu đã dùng để suy ra."""

    employee: dict[str, Any]
    business_date: str
    deadline_at: datetime
    schedule: EffectiveSchedule
    resolution: Resolution
    checkin: dict[str, Any] | None  # bản ghi xác nhận nếu có


class StatusResolver:
    """Tính trạng thái check-in; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        checkins: CheckinRepository,
        leaves: LeaveRepository,
        holidays: HolidayRepository,
        schedules: ScheduleResolver,
    ) -> None:
        self._checkins = checkins
        self._leaves = leaves
        self._holidays = holidays
        self._schedules = schedules

    async def schedules_for(self, employees: list[dict[str, Any]]) -> dict[ObjectId, EffectiveSchedule]:
        return await self._schedules.for_employees(employees)

    async def default_business_date(self, now: datetime) -> date:
        """Ngày nghiệp vụ hôm nay theo múi giờ của lịch mặc định (dùng khi xem cả nhóm mà không chọn ngày)."""
        default = await self._schedules.default_schedule()
        return to_business_date(now, default.timezone)

    async def resolve_many(
        self,
        employees: list[dict[str, Any]],
        business_date: date,
        now: datetime,
        schedules: dict[ObjectId, EffectiveSchedule] | None = None,
    ) -> dict[ObjectId, ResolvedStatus]:
        """Trạng thái của từng nhân viên trong `business_date`; trả `{employee_id: ResolvedStatus}`.

        Tham số:
            schedules: lịch hiệu lực đã tra sẵn (bỏ trống thì tự tra) để tránh tra hai lần khi nơi gọi đã cần lịch.
            now: thời điểm hiện tại (UTC), dùng đánh dấu quá hạn.
        """
        if not employees:
            return {}
        iso_date = business_date.isoformat()
        schedule_by_employee = schedules or await self._schedules.for_employees(employees)
        employee_ids = [employee["_id"] for employee in employees]

        checkin_by_employee = {doc["employee_id"]: doc for doc in await self._checkins.find_on(employee_ids, iso_date)}
        leave_parts: dict[ObjectId, list[DayPart]] = {}
        for leave in await self._leaves.find_approved_covering(employee_ids, iso_date):
            leave_parts.setdefault(leave["employee_id"], []).append(DayPart(leave["day_part"]))
        is_holiday = await self._holidays.is_holiday(iso_date)

        resolved: dict[ObjectId, ResolvedStatus] = {}
        for employee in employees:
            schedule = schedule_by_employee[employee["_id"]]
            checkin = checkin_by_employee.get(employee["_id"])
            deadline_at = deadline_at_utc(business_date, schedule.deadline, schedule.timezone)
            inputs = StatusInputs(
                is_active=employee["status"] == EmploymentStatus.ACTIVE.value,
                business_weekday=business_date.isoweekday(),
                schedule_weekdays=schedule.weekdays,
                is_holiday=is_holiday,
                leave_parts=tuple(leave_parts.get(employee["_id"], [])),
                confirmed_at=checkin["confirmed_at"] if checkin else None,
                deadline_at=deadline_at,
            )
            resolved[employee["_id"]] = ResolvedStatus(
                employee=employee,
                business_date=iso_date,
                deadline_at=deadline_at,
                schedule=schedule,
                resolution=resolve_status(inputs, now),
                checkin=checkin,
            )
        return resolved
