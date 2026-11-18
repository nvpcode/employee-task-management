"""Router tổng của API v1: gắn router từng feature và áp CSRF cho toàn bộ.

Thêm feature mới: import `router` của feature đó và `include_router` ở đây (không chứa logic nghiệp vụ).
"""

from fastapi import APIRouter, Depends

from app.features.auth.csrf import csrf_protect
from app.features.auth.router import router as auth_router
from app.features.departments.router import router as departments_router
from app.features.employees.router import router as employees_router
from app.features.health.router import router as health_router

api_v1_router = APIRouter(prefix="/api/v1", dependencies=[Depends(csrf_protect)])

api_v1_router.include_router(health_router)
api_v1_router.include_router(auth_router)
api_v1_router.include_router(employees_router)
api_v1_router.include_router(departments_router)
