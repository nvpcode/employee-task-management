"""Endpoint xem nhật ký (chỉ ADMIN): `/api/v1/audit-logs`, `/api/v1/audit-logs/actions`, `/api/v1/login-logs`."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.features.audit.deps import get_audit_read_service, require_admin
from app.features.audit.read_schemas import (
    ActionOption,
    AuditLogFilter,
    AuditLogOut,
    LoginLogFilter,
    LoginLogOut,
)
from app.features.audit.read_service import AuditReadService
from app.shared.pagination import Page, PageParams

# Gắn quyền ở cấp router để không thể quên ở endpoint nào.
router = APIRouter(tags=["audit"], dependencies=[Depends(require_admin)])

Service = Annotated[AuditReadService, Depends(get_audit_read_service)]


@router.get("/audit-logs", response_model=Page[AuditLogOut])
async def list_audit_logs(
    filters: Annotated[AuditLogFilter, Query()], params: Annotated[PageParams, Query()], service: Service
) -> Page[AuditLogOut]:
    """Nhật ký thay đổi dữ liệu, mới nhất trước; `from_date`/`to_date` theo ngày nghiệp vụ."""
    return await service.list_audit_logs(filters, params)


@router.get("/audit-logs/actions", response_model=list[ActionOption])
async def list_audit_actions(service: Service) -> list[ActionOption]:
    """Mã hành động kèm nhãn tiếng Việt để dựng ô lọc."""
    return service.list_actions()


@router.get("/login-logs", response_model=Page[LoginLogOut])
async def list_login_logs(
    filters: Annotated[LoginLogFilter, Query()], params: Annotated[PageParams, Query()], service: Service
) -> Page[LoginLogOut]:
    """Lịch sử đăng nhập (thành công và thất bại), mới nhất trước."""
    return await service.list_login_logs(filters, params)
