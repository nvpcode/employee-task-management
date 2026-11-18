"""Endpoint HTTP nghỉ phép (docs/spec.md §8): `/api/v1/leaves`. Quyền chi tiết do service kiểm tra theo phạm vi."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.principal import AuthUser
from app.features.auth.deps import get_active_user
from app.features.leaves.deps import get_leave_service
from app.features.leaves.schemas import (
    LeaveCreate,
    LeaveDecision,
    LeaveListQuery,
    LeaveOut,
    LeavePreviewOut,
    LeavePreviewQuery,
)
from app.features.leaves.service import LeaveService
from app.shared.pagination import Page, PageParams

router = APIRouter(prefix="/leaves", tags=["leaves"])

Service = Annotated[LeaveService, Depends(get_leave_service)]
ActiveUser = Annotated[AuthUser, Depends(get_active_user)]


@router.get("", response_model=Page[LeaveOut])
async def list_leaves(
    filters: Annotated[LeaveListQuery, Query()],
    params: Annotated[PageParams, Query()],
    actor: ActiveUser,
    service: Service,
) -> Page[LeaveOut]:
    """Danh sách đơn nghỉ theo phạm vi quyền (HR/ADMIN: tất cả; MANAGER: nhóm mình; EMPLOYEE: của mình)."""
    return await service.list_leaves(actor, filters, params)


@router.get("/preview", response_model=LeavePreviewOut)
async def preview_leave(
    query: Annotated[LeavePreviewQuery, Query()], actor: ActiveUser, service: Service
) -> LeavePreviewOut:
    """Xem trước số ngày làm việc bị trừ của một khoảng nghỉ (theo lịch của chính người gọi và ngày lễ công ty)."""
    return await service.preview(actor, query)


@router.post("", response_model=LeaveOut, status_code=status.HTTP_201_CREATED)
async def create_leave(body: LeaveCreate, actor: ActiveUser, service: Service) -> LeaveOut:
    """Tạo đơn nghỉ (chờ duyệt). Nghỉ nửa ngày dùng `day_part` = `morning` hoặc `afternoon`."""
    return await service.create_leave(actor, body)


@router.post("/{leave_id}/approve", response_model=LeaveOut)
async def approve_leave(
    leave_id: str, actor: ActiveUser, service: Service, body: LeaveDecision | None = None
) -> LeaveOut:
    """Duyệt đơn (quản lý trực tiếp hoặc HR/ADMIN; không tự duyệt đơn của mình)."""
    return await service.approve(actor, leave_id, body.note if body else None)


@router.post("/{leave_id}/reject", response_model=LeaveOut)
async def reject_leave(
    leave_id: str, actor: ActiveUser, service: Service, body: LeaveDecision | None = None
) -> LeaveOut:
    """Từ chối đơn (cùng quyền như duyệt)."""
    return await service.reject(actor, leave_id, body.note if body else None)


@router.post("/{leave_id}/cancel", response_model=LeaveOut)
async def cancel_leave(
    leave_id: str, actor: ActiveUser, service: Service, body: LeaveDecision | None = None
) -> LeaveOut:
    """Hủy đơn. Chủ đơn hủy đơn đã duyệt chỉ được trước ngày nghỉ; HR/ADMIN hủy đơn đã bắt đầu phải kèm `note`."""
    return await service.cancel(actor, leave_id, body.note if body else None)
