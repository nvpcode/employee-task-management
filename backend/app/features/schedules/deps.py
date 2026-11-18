"""Dựng service/resolver của lịch làm việc cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.schedules.effective import ScheduleResolver
from app.features.schedules.repository import ScheduleRepository
from app.features.schedules.service import ScheduleService


def get_schedule_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> ScheduleService:
    return ScheduleService(ScheduleRepository(db), AuditLogger(db))


def get_schedule_resolver(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> ScheduleResolver:
    return ScheduleResolver(ScheduleRepository(db), settings)
