"""Endpoint HTTP quản trị thông báo (docs/spec.md §8): `/api/v1/notifications` và `/api/v1/notification-rules`.

Hai router để đúng tiền tố đường dẫn; cả hai cần `include_router` ở `api/v1.py`.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.features.notifications.admin_schemas import (
    NotificationListQuery,
    NotificationOut,
    NotificationSummaryOut,
    NotificationSummaryQuery,
    RuleOut,
    RuleUpdate,
)
from app.features.notifications.admin_service import NotificationAdminService
from app.features.notifications.deps import AdminUser, ViewerUser, get_notification_admin_service
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/notifications", tags=["notifications"])
rules_router = APIRouter(prefix="/notification-rules", tags=["notifications"])

Service = Annotated[NotificationAdminService, Depends(get_notification_admin_service)]


@router.get("", response_model=Page[NotificationOut])
async def list_notifications(
    filters: Annotated[NotificationListQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: ViewerUser,
    service: Service,
) -> Page[NotificationOut]:
    """Nhật ký gửi email (ADMIN: tất cả; MANAGER: liên quan nhân viên trực tiếp của mình), lọc theo trạng thái và ngày."""
    return await service.list_logs(actor, filters, params)


@router.get("/summary", response_model=NotificationSummaryOut)
async def notification_summary(
    filters: Annotated[NotificationSummaryQuery, Query()], actor: ViewerUser, service: Service
) -> NotificationSummaryOut:
    """Số thông báo theo trạng thái trong khoảng ngày, kèm số cần xử lý thủ công."""
    return await service.summary(actor, filters)


@router.post("/{notification_id}/retry", response_model=NotificationOut)
async def retry_notification(notification_id: str, actor: AdminUser, service: Service) -> NotificationOut:
    """Gửi lại thông báo thất bại (ADMIN). Thông báo không ở trạng thái thất bại trả 409."""
    return await service.retry(actor, notification_id)


@rules_router.get("", response_model=list[RuleOut])
async def list_rules(actor: AdminUser, service: Service) -> list[RuleOut]:
    """Các quy tắc nhắc (ADMIN)."""
    return await service.list_rules(actor)


@rules_router.patch("/{code}", response_model=RuleOut)
async def update_rule(code: str, body: RuleUpdate, actor: AdminUser, service: Service) -> RuleOut:
    """Bật/tắt hoặc đổi giờ một quy tắc (ADMIN). Có hiệu lực trong vòng một phút và được ghi audit log."""
    return await service.update_rule(actor, code, body)
