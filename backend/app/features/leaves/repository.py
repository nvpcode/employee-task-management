"""Truy cập collection `leave_requests`. Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from collections.abc import Iterable
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.leaves.schemas import LeaveStatus

# Trạng thái còn "chiếm chỗ" trong lịch: đơn đang chờ hoặc đã duyệt mới gây xung đột với đơn mới.
_ACTIVE_STATUSES = [LeaveStatus.PENDING.value, LeaveStatus.APPROVED.value]


class LeaveRepository:
    """Repository đơn nghỉ; ngày lưu dạng chuỗi `YYYY-MM-DD` nên so sánh chữ cái đúng thứ tự thời gian."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.LEAVE_REQUESTS]

    async def get_by_id(self, leave_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": leave_id})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        await self._col.insert_one(document)
        return document

    async def update(self, leave_id: ObjectId, fields: dict[str, Any]) -> dict[str, Any] | None:
        return await self._col.find_one_and_update(
            {"_id": leave_id}, {"$set": fields}, return_document=ReturnDocument.AFTER
        )

    async def delete(self, leave_id: ObjectId) -> None:
        """Xóa hẳn một đơn. Chỉ dùng để rút lại đơn vừa chèn khi phát hiện hai đơn xung đột đua nhau (xem service)."""
        await self._col.delete_one({"_id": leave_id})

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo bộ lọc, đơn bắt đầu muộn nhất lên đầu; trả `(các bản ghi của trang, tổng số)`."""
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort([("from_date", DESCENDING), ("_id", DESCENDING)]).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def find_active_overlapping(self, employee_id: ObjectId, from_date: str, to_date: str) -> list[dict[str, Any]]:
        """Các đơn đang chờ/đã duyệt của một người có khoảng ngày giao với `[from_date, to_date]`."""
        query = {
            "employee_id": employee_id,
            "status": {"$in": _ACTIVE_STATUSES},
            "from_date": {"$lte": to_date},
            "to_date": {"$gte": from_date},
        }
        return await self._col.find(query).to_list(length=None)

    async def find_approved_covering(self, employee_ids: Iterable[ObjectId], iso_date: str) -> list[dict[str, Any]]:
        """Các đơn ĐÃ DUYỆT của nhóm nhân viên có bao gồm ngày `iso_date` (dùng suy ra trạng thái miễn trừ)."""
        ids = list(employee_ids)
        if not ids:
            return []
        query = {
            "employee_id": {"$in": ids},
            "status": LeaveStatus.APPROVED.value,
            "from_date": {"$lte": iso_date},
            "to_date": {"$gte": iso_date},
        }
        return await self._col.find(query).to_list(length=None)
