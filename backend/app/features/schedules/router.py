"""Endpoint HTTP lịch làm việc (docs/spec.md §8): `/api/v1/work-schedules`. Chỉ HR/ADMIN."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import require_roles
from app.features.schedules.deps import get_schedule_service
from app.features.schedules.schemas import ScheduleCreate, ScheduleOut, ScheduleUpdate
from app.features.schedules.service import ScheduleService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/work-schedules", tags=["work-schedules"])

Service = Annotated[ScheduleService, Depends(get_schedule_service)]
HrUser = Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR))]


@router.get("", response_model=Page[ScheduleOut])
async def list_schedules(params: Annotated[PageParams, Query()], _: HrUser, service: Service) -> Page[ScheduleOut]:
    """Danh sách lịch làm việc."""
    return await service.list_schedules(params)


@router.post("", response_model=ScheduleOut, status_code=status.HTTP_201_CREATED)
async def create_schedule(body: ScheduleCreate, actor: HrUser, service: Service) -> ScheduleOut:
    """Tạo lịch làm việc (ngày làm, múi giờ, hạn xác nhận)."""
    return await service.create_schedule(actor, body)


@router.patch("/{schedule_id}", response_model=ScheduleOut)
async def update_schedule(schedule_id: str, body: ScheduleUpdate, actor: HrUser, service: Service) -> ScheduleOut:
    """Cập nhật lịch hoặc đặt làm mặc định / ngừng sử dụng."""
    return await service.update_schedule(actor, schedule_id, body)
