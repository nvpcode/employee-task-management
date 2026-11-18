"""Dựng `DepartmentService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.departments.repository import DepartmentRepository
from app.features.departments.service import DepartmentService
from app.features.employees.repository import EmployeeRepository


def get_department_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> DepartmentService:
    """Ghép service với các repository dùng cùng một database."""
    return DepartmentService(DepartmentRepository(db), EmployeeRepository(db), AuditLogger(db))
