"""Dependency của feature xem nhật ký: dựng service và chặn quyền ADMIN."""

from typing import Annotated

from fastapi import Depends
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.core.roles import Role
from app.db.client import get_db
from app.features.audit.read_repository import AuditReadRepository
from app.features.audit.read_service import AuditReadService
from app.features.auth.deps import require_roles

# Nhật ký chứa IP, email thử đăng nhập và lịch sử đổi quyền nên chỉ ADMIN được xem (HR cũng không).
require_admin = require_roles(Role.ADMIN)


def get_audit_read_service(
    db: Annotated[AsyncDatabase, Depends(get_db)], settings: Annotated[Settings, Depends(get_settings)]
) -> AuditReadService:
    return AuditReadService(AuditReadRepository(db), settings.app_timezone)
