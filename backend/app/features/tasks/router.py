"""Endpoint HTTP task (docs/spec.md §8): `/api/v1/tasks`. Quyền chi tiết do service kiểm tra theo phạm vi."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.features.auth.deps import get_active_user
from app.features.tasks.deps import get_task_service
from app.features.tasks.schemas import ChecklistReplace, TaskCreate, TaskListQuery, TaskOut, TaskUpdate
from app.features.tasks.service import TaskService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/tasks", tags=["tasks"])

Service = Annotated[TaskService, Depends(get_task_service)]
ActiveUser = Annotated[AuthUser, Depends(get_active_user)]


@router.get("", response_model=Page[TaskOut])
async def list_tasks(
    filters: Annotated[TaskListQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: ActiveUser,
    service: Service,
) -> Page[TaskOut]:
    """Danh sách task theo phạm vi quyền; `mine=true` chỉ lấy task được giao cho chính mình."""
    return await service.list_tasks(actor, filters, params)


@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
async def create_task(body: TaskCreate, actor: ActiveUser, service: Service) -> TaskOut:
    """Tạo task (quản lý/HR giao cho nhóm; nhân viên tạo task cá nhân cho chính mình)."""
    return await service.create_task(actor, body)


@router.get("/{task_id}", response_model=TaskOut)
async def get_task(task_id: str, actor: ActiveUser, service: Service) -> TaskOut:
    """Chi tiết task (kèm checklist)."""
    return await service.get_task(actor, task_id)


@router.patch("/{task_id}", response_model=TaskOut)
async def update_task(task_id: str, body: TaskUpdate, actor: ActiveUser, service: Service) -> TaskOut:
    """Sửa task. Người được giao chỉ đổi được `status`; sửa nội dung cần quyền quản lý task."""
    return await service.update_task(actor, task_id, body)


@router.patch("/{task_id}/checklist", response_model=TaskOut)
async def replace_checklist(task_id: str, body: ChecklistReplace, actor: ActiveUser, service: Service) -> TaskOut:
    """Thay toàn bộ checklist con. Người được giao chỉ tick/bỏ tick; thêm/xóa/đổi tên mục cần quyền sửa nội dung."""
    return await service.replace_checklist(actor, task_id, body)
