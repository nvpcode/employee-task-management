"""Truy cập collection `notification_rules`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from typing import Any

from pymongo import ASCENDING
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.db import collections


class NotificationRuleRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.NOTIFICATION_RULES]

    async def list_enabled(self) -> list[dict[str, Any]]:
        """Các quy tắc đang bật, theo mức (nhắc lần 1 trước lần 2 trước báo quản lý)."""
        return await self._col.find({"enabled": True}).sort("level", ASCENDING).to_list(length=None)

    async def insert_if_missing(self, document: dict[str, Any]) -> bool:
        """Thêm quy tắc nếu chưa có mã đó; trả True nếu vừa thêm. Không ghi đè quy tắc đã có (Admin có thể đã chỉnh)."""
        try:
            await self._col.insert_one(document)
        except DuplicateKeyError:
            return False
        return True
