"""Dựng `CheckinService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import get_db
from app.features.checkins.repository import CheckinRepository
from app.features.checkins.service import CheckinService
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import EmployeeRepository
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.repository import LeaveRepository
from app.features.schedules.effective import ScheduleResolver
from app.features.schedules.repository import ScheduleRepository
from app.features.tasks.repository import TaskRepository


def get_checkin_service(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> CheckinService:
    """Ghép service với các repository dùng cùng một database."""
    checkins = CheckinRepository(db)
    resolver = StatusResolver(
        checkins,
        LeaveRepository(db),
        HolidayRepository(db),
        ScheduleResolver(ScheduleRepository(db), settings),
    )
    return CheckinService(checkins, EmployeeRepository(db), TaskRepository(db), resolver, settings)
