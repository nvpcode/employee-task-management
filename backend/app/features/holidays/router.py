"""Endpoint HTTP ngày lễ (docs/spec.md §8): `/api/v1/holidays`. Mọi người dùng xem được; HR/ADMIN thêm/xóa."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import get_active_user, require_roles
from app.features.holidays.deps import get_holiday_service
from app.features.holidays.schemas import HolidayCreate, HolidayListQuery, HolidayOut
from app.features.holidays.service import HolidayService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/holidays", tags=["holidays"])

Service = Annotated[HolidayService, Depends(get_holiday_service)]
HrUser = Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR))]


@router.get("", response_model=Page[HolidayOut])
async def list_holidays(
    filters: Annotated[HolidayListQuery, Query()],
    params: Annotated[PageParams, Query()],
    _: Annotated[AuthUser, Depends(get_active_user)],
    service: Service,
) -> Page[HolidayOut]:
    """Danh sách ngày lễ (lọc theo năm); nhân viên cần xem để biết ngày nào không phải check-in."""
    return await service.list_holidays(filters, params)


@router.post("", response_model=HolidayOut, status_code=status.HTTP_201_CREATED)
async def create_holiday(body: HolidayCreate, actor: HrUser, service: Service) -> HolidayOut:
    """Thêm ngày lễ (HR/ADMIN)."""
    return await service.create_holiday(actor, body)


@router.delete("/{holiday_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_holiday(holiday_id: str, actor: HrUser, service: Service) -> None:
    """Xóa ngày lễ (HR/ADMIN)."""
    await service.delete_holiday(actor, holiday_id)
