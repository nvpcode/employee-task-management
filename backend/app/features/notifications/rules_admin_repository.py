"""Đọc và sửa collection `notification_rules` cho màn quản trị. Chỉ thao tác DB; luật nghiệp vụ nằm ở service."""

from datetime import datetime
from typing import Any

from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections


class NotificationRuleAdminRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.NOTIFICATION_RULES]

    async def list_all(self) -> list[dict[str, Any]]:
        """Mọi quy tắc (cả đang tắt), theo mức."""
        return await self._col.find({}).sort("level", ASCENDING).to_list(length=None)

    async def get_by_code(self, code: str) -> dict[str, Any] | None:
        return await self._col.find_one({"code": code})

    async def update_fields(self, code: str, fields: dict[str, Any], now: datetime) -> dict[str, Any] | None:
        """Ghi các trường đã đổi và trả quy tắc mới. Beat đọc quy tắc từ DB mỗi phút nên có hiệu lực ngay."""
        return await self._col.find_one_and_update(
            {"code": code},
            {"$set": {**fields, "updated_at": now}},
            return_document=ReturnDocument.AFTER,
        )
