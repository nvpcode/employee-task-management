"""Dựng `TaskService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.departments.repository import DepartmentRepository
from app.features.employees.repository import EmployeeRepository
from app.features.tasks.repository import TaskRepository
from app.features.tasks.service import TaskService


def get_task_service(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> TaskService:
    return TaskService(TaskRepository(db), EmployeeRepository(db), DepartmentRepository(db), AuditLogger(db), settings)
