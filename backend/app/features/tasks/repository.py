"""Truy cập collection `tasks`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from typing import Any

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.tasks.queries import build_in_effect_query

# Thứ hạng ưu tiên để sắp xếp: số nhỏ = quan trọng hơn.
_PRIORITY_RANK = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
_NO_DUE_DATE = "9999-12-31"  # task không có hạn xếp sau các task có hạn


class TaskRepository:
    """Repository task; ngày lưu dạng chuỗi `YYYY-MM-DD`."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.TASKS]

    async def get_by_id(self, task_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": task_id})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        await self._col.insert_one(document)
        return document

    async def update(self, task_id: ObjectId, fields: dict[str, Any]) -> dict[str, Any] | None:
        return await self._col.find_one_and_update(
            {"_id": task_id}, {"$set": fields}, return_document=ReturnDocument.AFTER
        )

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo bộ lọc, task mới cập nhật lên đầu; trả `(các bản ghi của trang, tổng số)`."""
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort([("updated_at", DESCENDING), ("_id", DESCENDING)]).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def find_in_effect(self, employee_id: ObjectId, iso_date: str) -> list[dict[str, Any]]:
        """Task đang có hiệu lực của nhân viên trong ngày, sắp theo ưu tiên rồi hạn (sắp trong Python: ưu tiên là chuỗi)."""
        docs = await self._col.find(build_in_effect_query(employee_id, iso_date)).to_list(length=200)
        return sorted(
            docs,
            key=lambda doc: (_PRIORITY_RANK.get(doc["priority"], 9), doc.get("due_date") or _NO_DUE_DATE),
        )
