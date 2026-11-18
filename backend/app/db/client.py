"""Tạo kết nối MongoDB (driver async của PyMongo) và dependency lấy database theo request."""

from fastapi import Request
from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings

_SERVER_SELECTION_TIMEOUT_MS = 5000  # chờ chọn server tối đa 5 giây để lỗi kết nối hiện ra sớm


def create_client(settings: Settings) -> AsyncMongoClient:
    """Tạo client dùng chung cho cả app.

    `tz_aware=True` để datetime đọc từ DB luôn có tzinfo UTC, tránh so sánh naive với aware.
    """
    return AsyncMongoClient(
        settings.mongodb_uri,
        tz_aware=True,
        serverSelectionTimeoutMS=_SERVER_SELECTION_TIMEOUT_MS,
    )


def get_db(request: Request) -> AsyncDatabase:
    """Dependency FastAPI: lấy database đã được gắn vào `app.state` lúc khởi động."""
    return request.app.state.db
