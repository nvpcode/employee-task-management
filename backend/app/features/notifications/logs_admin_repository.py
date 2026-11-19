"""Truy vấn nhật ký gửi phục vụ màn quản trị (đọc danh sách, đếm theo trạng thái, đặt lại thông báo thất bại).

Tách khỏi `logs_repository.py` (dùng cho luồng chạy nền) để hai bên không lẫn trách nhiệm và không đổi hành vi nền.
"""

from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.notifications.schemas import LogStatus


class NotificationLogAdminRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.NOTIFICATION_LOGS]

    async def get(self, log_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": log_id})

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo bộ lọc, ngày mới nhất lên đầu; trả `(các bản ghi của trang, tổng số)`."""
        total = await self._col.count_documents(query)
        cursor = (
            self._col.find(query)
            .sort([("business_date", DESCENDING), ("created_at", DESCENDING), ("_id", DESCENDING)])
            .skip(skip)
            .limit(limit)
        )
        return await cursor.to_list(length=limit), total

    async def count_by_status(self, query: dict[str, Any]) -> dict[str, int]:
        """Số thông báo theo từng trạng thái thật, trong một lượt aggregate."""
        cursor = await self._col.aggregate([{"$match": query}, {"$group": {"_id": "$status", "count": {"$sum": 1}}}])
        return {row["_id"]: row["count"] async for row in cursor}

    async def reset_failed(self, log_id: ObjectId, now: datetime) -> dict[str, Any] | None:
        """Đặt một thông báo `failed` về `pending` để Beat đưa lại hàng đợi; nguyên tử, trả bản ghi mới hoặc None.

        Điều kiện `status == failed` nằm ngay trong bộ lọc cập nhật nên hai Admin bấm cùng lúc chỉ một bên thành công, và
        không bao giờ đặt lại một thông báo đang được worker xử lý. Giữ nguyên `created_at` có chủ ý: `find_stuck` coi
        `pending` cũ hơn thời gian ân hạn là "bị bỏ quên" và đưa lại hàng đợi ở tick kế tiếp.
        """
        return await self._col.find_one_and_update(
            {"_id": log_id, "status": LogStatus.FAILED.value},
            {
                "$set": {
                    "status": LogStatus.PENDING.value,
                    "attempts": 0,
                    "last_error": None,
                    "next_retry_at": None,
                    "locked_at": None,
                    "updated_at": now,
                }
            },
            return_document=ReturnDocument.AFTER,
        )
