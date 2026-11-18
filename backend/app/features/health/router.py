"""Endpoint healthcheck `/api/v1/health` cho Docker/giám sát; không cần đăng nhập, không lộ dữ liệu nghiệp vụ."""

import logging
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from pymongo.asynchronous.database import AsyncDatabase

from app.db.client import get_db

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(db: Annotated[AsyncDatabase, Depends(get_db)]) -> JSONResponse:
    """Trả 200 nếu API và MongoDB đều phản hồi, 503 nếu MongoDB không kết nối được."""
    try:
        await db.command("ping")
    except Exception:  # noqa: BLE001 - mọi lỗi kết nối đều coi là "mongo down"; chi tiết ghi log, không trả ra ngoài
        logger.exception("Healthcheck: MongoDB không phản hồi")
        return JSONResponse({"status": "degraded", "mongo": "down"}, status_code=503)
    return JSONResponse({"status": "ok", "mongo": "up"})
