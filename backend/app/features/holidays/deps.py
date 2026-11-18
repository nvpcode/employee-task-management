"""Dựng `HolidayService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.holidays.repository import HolidayRepository
from app.features.holidays.service import HolidayService


def get_holiday_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> HolidayService:
    return HolidayService(HolidayRepository(db), AuditLogger(db))
