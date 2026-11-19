"""Endpoint HTTP báo cáo (docs/spec.md §8): `/api/v1/reports`. Chỉ MANAGER/HR/ADMIN; EMPLOYEE nhận 403."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.deps import require_roles
from app.features.reports.deps import get_report_service
from app.features.reports.schemas import (
    CheckinSummaryOut,
    CheckinSummaryQuery,
    TaskSummaryOut,
    TaskSummaryQuery,
)
from app.features.reports.service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])

Service = Annotated[ReportService, Depends(get_report_service)]
ReportViewer = Annotated[AuthUser, Depends(require_roles(Role.ADMIN, Role.HR, Role.MANAGER))]


@router.get("/checkin-summary", response_model=CheckinSummaryOut)
async def get_checkin_summary(
    filters: Annotated[CheckinSummaryQuery, Query()], actor: ReportViewer, service: Service
) -> CheckinSummaryOut:
    """Tổng hợp check-in theo khoảng ngày (tối đa 31 ngày, mặc định hôm nay) và danh sách người chưa xác nhận/trễ."""
    return await service.checkin_summary(actor, filters)


@router.get("/task-summary", response_model=TaskSummaryOut)
async def get_task_summary(
    filters: Annotated[TaskSummaryQuery, Query()], actor: ReportViewer, service: Service
) -> TaskSummaryOut:
    """Phân bổ task theo trạng thái, số quá hạn, theo phòng ban và theo người phụ trách."""
    return await service.task_summary(actor, filters)
