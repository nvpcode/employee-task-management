"""Endpoint HTTP của phòng ban (docs/spec.md §8): `/api/v1/departments`. Chỉ HR/ADMIN."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import require_roles
from app.features.departments.deps import get_department_service
from app.features.departments.schemas import DepartmentCreate, DepartmentListQuery, DepartmentOut, DepartmentUpdate
from app.features.departments.service import DepartmentService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/departments", tags=["departments"])

Service = Annotated[DepartmentService, Depends(get_department_service)]
HrUser = Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR))]


@router.get("", response_model=Page[DepartmentOut])
async def list_departments(
    filters: Annotated[DepartmentListQuery, Query()],
    params: Annotated[PageParams, Query()],
    _: HrUser,
    service: Service,
) -> Page[DepartmentOut]:
    """Danh sách phòng ban."""
    return await service.list_departments(filters, params)


@router.post("", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED)
async def create_department(body: DepartmentCreate, actor: HrUser, service: Service) -> DepartmentOut:
    """Tạo phòng ban."""
    return await service.create_department(actor, body)


@router.get("/{department_id}", response_model=DepartmentOut)
async def get_department(department_id: str, _: HrUser, service: Service) -> DepartmentOut:
    """Chi tiết phòng ban."""
    return await service.get_department(department_id)


@router.patch("/{department_id}", response_model=DepartmentOut)
async def update_department(
    department_id: str, body: DepartmentUpdate, actor: HrUser, service: Service
) -> DepartmentOut:
    """Cập nhật hoặc lưu trữ phòng ban (`is_active=false`); bị chặn nếu còn nhân viên đang làm việc."""
    return await service.update_department(actor, department_id, body)
