"""Đọc dữ liệu phục vụ báo cáo (chỉ đọc, không ghi). Chỉ thao tác DB, không có quy tắc nghiệp vụ."""

from collections.abc import Iterable
from typing import Any

from bson import ObjectId
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections

MAX_TASKS_SCAN = 10_000  # trần số task đọc một lần; vượt thì yêu cầu thu hẹp bộ lọc thay vì quét vô hạn


class ReportRepository:
    """Truy vấn tối thiểu cho báo cáo: task (chỉ vài trường cần tổng hợp) và tên phòng ban."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._tasks: AsyncCollection = db[collections.TASKS]
        self._departments: AsyncCollection = db[collections.DEPARTMENTS]

    async def find_tasks(self, query: dict[str, Any], limit: int = MAX_TASKS_SCAN) -> list[dict[str, Any]]:
        """Task khớp bộ lọc, chỉ lấy các trường dùng để đếm (nhẹ hơn nhiều so với đọc cả document)."""
        projection = {"status": 1, "due_date": 1, "department_id": 1, "assignee_ids": 1}
        return await self._tasks.find(query, projection).to_list(length=limit)

    async def department_names(self, department_ids: Iterable[ObjectId]) -> dict[ObjectId, str]:
        """Tên phòng ban theo id trong một truy vấn (tránh N+1)."""
        ids = list(set(department_ids))
        if not ids:
            return {}
        docs = await self._departments.find({"_id": {"$in": ids}}, {"name": 1}).to_list(length=len(ids))
        return {doc["_id"]: doc["name"] for doc in docs}
