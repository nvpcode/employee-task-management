"""Cầu nối giữa tác vụ Celery (đồng bộ) và mã nghiệp vụ (async): mở kết nối MongoDB cho đúng một lần chạy."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings, get_settings
from app.db.client import create_client


@asynccontextmanager
async def open_database() -> AsyncIterator[tuple[AsyncDatabase, Settings]]:
    """Mở client MongoDB cho một lần chạy tác vụ rồi đóng.

    Vì sao mỗi lần một client: mỗi tác vụ dùng `asyncio.run` với vòng lặp sự kiện riêng, mà client async gắn với vòng lặp đã tạo
    ra nó nên không dùng lại giữa các lần chạy được. Chi phí không đáng kể ở quy mô một phút một lần.
    """
    settings = get_settings()
    client = create_client(settings)
    try:
        yield client[settings.mongodb_db], settings
    finally:
        await client.close()
