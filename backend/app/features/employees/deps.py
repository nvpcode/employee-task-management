"""Dựng `EmployeeService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.departments.repository import DepartmentRepository
from app.features.employees.repository import EmployeeRepository
from app.features.employees.service import EmployeeService
from app.features.schedules.repository import ScheduleRepository


def get_employee_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> EmployeeService:
    """Ghép service với các repository dùng cùng một database."""
    return EmployeeService(EmployeeRepository(db), DepartmentRepository(db), ScheduleRepository(db), AuditLogger(db))
