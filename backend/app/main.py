"""Điểm vào FastAPI: chỉ lắp ráp (cấu hình, middleware, router, vòng đời). Không chứa logic nghiệp vụ."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_v1_router
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.core.middleware import RequestIdMiddleware
from app.db.client import create_client
from app.db.indexes import ensure_indexes

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Mở kết nối MongoDB, đảm bảo index, rồi đóng kết nối khi tắt app."""
    settings = get_settings()
    client = create_client(settings)
    app.state.db = client[settings.mongodb_db]
    await ensure_indexes(app.state.db)
    logger.info("Backend đã khởi động (env=%s)", settings.app_env)
    try:
        yield
    finally:
        await client.close()


def create_app() -> FastAPI:
    """Tạo ứng dụng FastAPI đã gắn middleware, xử lý lỗi và router v1."""
    settings = get_settings()
    configure_logging()

    app = FastAPI(title="EDTMS API", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_base_url],
        allow_credentials=True,  # cần để trình duyệt gửi cookie phiên
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-CSRF-Token"],
    )
    app.add_middleware(RequestIdMiddleware)
    register_exception_handlers(app)
    app.include_router(api_v1_router)
    return app


app = create_app()
