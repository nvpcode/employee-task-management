"""Endpoint HTTP của nhân viên (docs/spec.md §8): `/api/v1/employees`. Chỉ nhận/trả dữ liệu, logic ở service."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import get_active_user, require_roles
from app.features.employees.deps import get_employee_service
from app.features.employees.schemas import EmployeeCreate, EmployeeListQuery, EmployeeOut, EmployeeUpdate
from app.features.employees.service import EmployeeService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/employees", tags=["employees"])

Service = Annotated[EmployeeService, Depends(get_employee_service)]


@router.get("", response_model=Page[EmployeeOut])
async def list_employees(
    filters: Annotated[EmployeeListQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR, Role.MANAGER))],
    service: Service,
) -> Page[EmployeeOut]:
    """Danh sách nhân viên theo phạm vi quyền (HR/ADMIN: toàn công ty; MANAGER: nhóm của mình)."""
    return await service.list_employees(actor, filters, params)


@router.post("", response_model=EmployeeOut, status_code=status.HTTP_201_CREATED)
async def create_employee(
    body: EmployeeCreate,
    actor: Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR))],
    service: Service,
) -> EmployeeOut:
    """Tạo nhân viên mới (HR/ADMIN)."""
    return await service.create_employee(actor, body)


@router.get("/{employee_id}", response_model=EmployeeOut)
async def get_employee(
    employee_id: str,
    actor: Annotated[AuthUser, Depends(get_active_user)],
    service: Service,
) -> EmployeeOut:
    """Xem hồ sơ; nhân viên xem mình, manager xem nhóm mình, HR/ADMIN xem tất cả."""
    return await service.get_employee(actor, employee_id)


@router.patch("/{employee_id}", response_model=EmployeeOut)
async def update_employee(
    employee_id: str,
    body: EmployeeUpdate,
    actor: Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR))],
    service: Service,
) -> EmployeeOut:
    """Cập nhật hồ sơ (HR/ADMIN); vô hiệu hóa bằng `status = inactive`."""
    return await service.update_employee(actor, employee_id, body)
