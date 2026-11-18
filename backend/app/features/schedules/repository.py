"""Truy cập collection `work_schedules`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from collections.abc import Iterable
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections


class ScheduleRepository:
    """Repository lịch làm việc; mỗi request tạo một instance gắn với database dùng chung."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.WORK_SCHEDULES]

    async def get_by_id(self, schedule_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": schedule_id})

    async def get_default(self) -> dict[str, Any] | None:
        """Lịch mặc định đang hoạt động (áp dụng cho nhân viên chưa gán lịch riêng); None nếu chưa có."""
        return await self._col.find_one({"is_default": True, "is_active": True})

    async def get_many(self, schedule_ids: Iterable[ObjectId]) -> list[dict[str, Any]]:
        ids = list(schedule_ids)
        if not ids:
            return []
        return await self._col.find({"_id": {"$in": ids}}).to_list(length=len(ids))

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        await self._col.insert_one(document)
        return document

    async def update(self, schedule_id: ObjectId, fields: dict[str, Any]) -> dict[str, Any] | None:
        return await self._col.find_one_and_update(
            {"_id": schedule_id}, {"$set": fields}, return_document=ReturnDocument.AFTER
        )

    async def search(self, skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách lịch, mặc định lên đầu rồi theo tên; trả `(các bản ghi của trang, tổng số)`."""
        total = await self._col.count_documents({})
        cursor = self._col.find({}).sort([("is_default", -1), ("name", ASCENDING)]).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def clear_default_except(self, keep_id: ObjectId) -> None:
        """Bỏ cờ mặc định của mọi lịch khác để chỉ còn đúng một lịch mặc định."""
        await self._col.update_many({"_id": {"$ne": keep_id}, "is_default": True}, {"$set": {"is_default": False}})
