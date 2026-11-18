"""Truy cập collection `daily_checkins`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from collections.abc import Iterable
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.checkins.schemas import DEFAULT_SHIFT_ID


class CheckinRepository:
    """Repository check-in; `business_date` lưu dạng chuỗi `YYYY-MM-DD`."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.DAILY_CHECKINS]

    async def get(self, employee_id: ObjectId, iso_date: str, shift_id: str = DEFAULT_SHIFT_ID) -> dict[str, Any] | None:
        return await self._col.find_one({"employee_id": employee_id, "business_date": iso_date, "shift_id": shift_id})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        """Thêm bản ghi; ném `DuplicateKeyError` nếu nhân viên đã xác nhận ngày đó (unique index là chốt chặn cuối)."""
        await self._col.insert_one(document)
        return document

    async def find_on(self, employee_ids: Iterable[ObjectId], iso_date: str) -> list[dict[str, Any]]:
        """Các bản ghi xác nhận của nhóm nhân viên trong một ngày (một truy vấn, không N+1)."""
        ids = list(employee_ids)
        if not ids:
            return []
        query = {"employee_id": {"$in": ids}, "business_date": iso_date, "shift_id": DEFAULT_SHIFT_ID}
        return await self._col.find(query).to_list(length=len(ids))

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Lịch sử xác nhận, ngày mới nhất lên đầu; trả `(các bản ghi của trang, tổng số)`."""
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort([("business_date", DESCENDING), ("confirmed_at", DESCENDING)])
        return await cursor.skip(skip).limit(limit).to_list(length=limit), total
