"""Endpoint HTTP Daily Check-in (docs/spec.md §8, §8.1): `/api/v1/daily-checkins`."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import get_active_user, require_roles
from app.features.checkins.deps import get_checkin_service
from app.features.checkins.schemas import (
    CheckinOut,
    ConfirmRequest,
    ConfirmResponse,
    HistoryQuery,
    TeamStatusOut,
    TeamStatusQuery,
    TodayOut,
)
from app.features.checkins.service import CheckinService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/daily-checkins", tags=["daily-checkins"])

Service = Annotated[CheckinService, Depends(get_checkin_service)]
ActiveUser = Annotated[AuthUser, Depends(get_active_user)]
TeamViewer = Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR, Role.MANAGER))]


@router.get("/today", response_model=TodayOut)
async def get_today(actor: ActiveUser, service: Service) -> TodayOut:
    """Trạng thái check-in hôm nay của chính mình, hạn xác nhận và các task đang có hiệu lực."""
    return await service.get_today(actor)


@router.post("/confirm", response_model=ConfirmResponse)
async def confirm_checkin(body: ConfirmRequest, actor: ActiveUser, service: Service) -> ConfirmResponse:
    """Xác nhận kế hoạch hôm nay. Idempotent: gọi lại giữ nguyên thời điểm xác nhận đầu tiên.

    Nhân viên lấy từ phiên đăng nhập; không nhận `employee_id` từ client.
    """
    return await service.confirm(actor, body.note)


@router.get("/history", response_model=Page[CheckinOut])
async def list_history(
    filters: Annotated[HistoryQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: ActiveUser,
    service: Service,
) -> Page[CheckinOut]:
    """Lịch sử xác nhận trong phạm vi quyền (của mình, nhóm mình, hoặc toàn công ty với HR/ADMIN)."""
    return await service.list_history(actor, filters, params)


@router.get("/team-status", response_model=TeamStatusOut)
async def get_team_status(
    filters: Annotated[TeamStatusQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: TeamViewer,
    service: Service,
) -> TeamStatusOut:
    """Ai đã/chưa xác nhận trong ngày (mặc định hôm nay) kèm tổng hợp; MANAGER chỉ thấy nhóm của mình."""
    return await service.team_status(actor, filters, params)
