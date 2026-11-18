"""Dựng `LeaveService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.employees.repository import EmployeeRepository
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.repository import LeaveRepository
from app.features.leaves.service import LeaveService
from app.features.schedules.effective import ScheduleResolver
from app.features.schedules.repository import ScheduleRepository


def get_leave_service(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> LeaveService:
    return LeaveService(
        LeaveRepository(db),
        EmployeeRepository(db),
        HolidayRepository(db),
        ScheduleResolver(ScheduleRepository(db), settings),
        AuditLogger(db),
        settings,
    )
