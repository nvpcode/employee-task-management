"""Dựng `ReportService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import get_db
from app.features.checkins.repository import CheckinRepository
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import EmployeeRepository
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.repository import LeaveRepository
from app.features.reports.repository import ReportRepository
from app.features.reports.service import ReportService
from app.features.schedules.effective import ScheduleResolver
from app.features.schedules.repository import ScheduleRepository


def get_report_service(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> ReportService:
    """Ghép service với các repository dùng cùng một database (bộ suy ra trạng thái giống màn check-in)."""
    resolver = StatusResolver(
        CheckinRepository(db),
        LeaveRepository(db),
        HolidayRepository(db),
        ScheduleResolver(ScheduleRepository(db), settings),
    )
    return ReportService(ReportRepository(db), EmployeeRepository(db), resolver)
