"""Dựng `NotificationAdminService` cho từng request (dependency injection của FastAPI)."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.principal import AuthUser
from app.db.client import get_db
from app.features.audit import AuditLogger
from app.features.auth.deps import require_roles
from app.features.employees.repository import EmployeeRepository
from app.features.notifications.admin_service import NotificationAdminService
from app.features.notifications.logs_admin_repository import NotificationLogAdminRepository
from app.features.notifications.permissions import MANAGE_ROLES, VIEW_ROLES
from app.features.notifications.rules_admin_repository import NotificationRuleAdminRepository

# Chặn vai trò thô ngay ở cửa vào; service vẫn kiểm tra lại để không phụ thuộc vào cách gắn router.
ViewerUser = Annotated[AuthUser, Depends(require_roles(*VIEW_ROLES))]
AdminUser = Annotated[AuthUser, Depends(require_roles(*MANAGE_ROLES))]


def get_notification_admin_service(db: Annotated[AsyncDatabase, Depends(get_db)]) -> NotificationAdminService:
    return NotificationAdminService(
        NotificationLogAdminRepository(db),
        NotificationRuleAdminRepository(db),
        EmployeeRepository(db),
        AuditLogger(db),
    )
