"""Router tổng của API v1: gắn router từng feature và áp CSRF cho toàn bộ.

Thêm feature mới: import `router` của feature đó và `include_router` ở đây (không chứa logic nghiệp vụ).
"""

from fastapi import APIRouter, Depends

from app.features.audit.router import router as audit_router
from app.features.auth.csrf import csrf_protect
from app.features.auth.router import router as auth_router
from app.features.checkins.router import router as checkins_router
from app.features.departments.router import router as departments_router
from app.features.employees.router import router as employees_router
from app.features.health.router import router as health_router
from app.features.holidays.router import router as holidays_router
from app.features.leaves.router import router as leaves_router
from app.features.notifications.router import router as notifications_router
from app.features.notifications.router import rules_router as notification_rules_router
from app.features.reports.router import router as reports_router
from app.features.schedules.router import router as schedules_router
from app.features.tasks.router import router as tasks_router

api_v1_router = APIRouter(prefix="/api/v1", dependencies=[Depends(csrf_protect)])

api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(employees_router)
api_v1_router.include_router(departments_router)
api_v1_router.include_router(schedules_router)
api_v1_router.include_router(holidays_router)
api_v1_router.include_router(leaves_router)
api_v1_router.include_router(tasks_router)
api_v1_router.include_router(checkins_router)
api_v1_router.include_router(reports_router)
api_v1_router.include_router(notifications_router)
api_v1_router.include_router(notification_rules_router)
api_v1_router.include_router(audit_router)
