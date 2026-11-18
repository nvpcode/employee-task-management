"""Truy cập collection `holidays`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from typing import Any

from bson import ObjectId
from pymongo import ASCENDING
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.holidays.schemas import SCOPE_COMPANY


class HolidayRepository:
    """Repository ngày lễ; ngày lưu dạng chuỗi `YYYY-MM-DD` nên so sánh/sắp xếp theo chữ cái đúng thứ tự thời gian."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.HOLIDAYS]

    async def get_by_id(self, holiday_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": holiday_id})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        """Thêm ngày lễ; ném `DuplicateKeyError` nếu ngày đó đã có."""
        await self._col.insert_one(document)
        return document

    async def delete(self, holiday_id: ObjectId) -> bool:
        """Xóa một ngày lễ; trả True nếu có bản ghi bị xóa."""
        result = await self._col.delete_one({"_id": holiday_id})
        return result.deleted_count == 1

    async def search(self, year: int | None, skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo năm (hoặc tất cả), sắp theo ngày tăng dần; trả `(các bản ghi của trang, tổng số)`."""
        query: dict[str, Any] = {"scope": SCOPE_COMPANY}
        if year is not None:
            query["date"] = {"$gte": f"{year:04d}-01-01", "$lte": f"{year:04d}-12-31"}
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort("date", ASCENDING).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def dates_between(self, from_date: str, to_date: str) -> set[str]:
        """Các ngày lễ công ty nằm trong `[from_date, to_date]` (dạng `YYYY-MM-DD`), dùng để đếm ngày làm việc."""
        query = {"scope": SCOPE_COMPANY, "date": {"$gte": from_date, "$lte": to_date}}
        return {doc["date"] async for doc in self._col.find(query, {"date": 1})}

    async def is_holiday(self, iso_date: str) -> bool:
        """Ngày `YYYY-MM-DD` có phải ngày lễ của công ty không."""
        return await self._col.count_documents({"date": iso_date, "scope": SCOPE_COMPANY}, limit=1) > 0
