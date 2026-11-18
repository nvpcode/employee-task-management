"""Truy cập collection `departments`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

import re
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections


class DepartmentRepository:
    """Repository phòng ban; mỗi request tạo một instance gắn với database dùng chung."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.DEPARTMENTS]

    async def get_by_id(self, department_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": department_id})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        """Thêm phòng ban; có thể ném `DuplicateKeyError` khi trùng `code`."""
        await self._col.insert_one(document)
        return document

    async def update(self, department_id: ObjectId, fields: dict[str, Any]) -> dict[str, Any] | None:
        """Cập nhật (`$set`) và trả document sau cập nhật; None nếu không tồn tại."""
        return await self._col.find_one_and_update(
            {"_id": department_id},
            {"$set": fields},
            return_document=ReturnDocument.AFTER,
        )

    async def search(
        self, *, is_active: bool | None, text: str | None, skip: int, limit: int
    ) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo bộ lọc, sắp theo mã; trả `(các bản ghi của trang, tổng số khớp)`."""
        query: dict[str, Any] = {}
        if is_active is not None:
            query["is_active"] = is_active
        if text and text.strip():
            pattern = re.escape(text.strip())  # chặn ký tự regex do người dùng nhập
            query["$or"] = [
                {"code": {"$regex": pattern, "$options": "i"}},
                {"name": {"$regex": pattern, "$options": "i"}},
            ]
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort("code", ASCENDING).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total
