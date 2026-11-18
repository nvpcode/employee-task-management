"""Dựng `LeaveService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.employees.repository import EmployeeRepository
from app.features.leaves.repository import LeaveRepository
from app.features.leaves.service import LeaveService


def get_leave_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> LeaveService:
    return LeaveService(LeaveRepository(db), EmployeeRepository(db), AuditLogger(db))
