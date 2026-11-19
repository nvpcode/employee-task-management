"""Đọc `audit_logs` và `login_logs` (chỉ đọc, không có quy tắc nghiệp vụ)."""

from collections.abc import Iterable
from typing import Any

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import DESCENDING
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections

# Loại tài nguyên trong audit -> (collection, trường tên). Chỉ liệt kê loại có tên đọc được; `leave` không có.
_RESOURCE_NAME_SOURCES: dict[str, tuple[str, str]] = {
    "employee": (collections.EMPLOYEES, "full_name"),
    "department": (collections.DEPARTMENTS, "name"),
    "schedule": (collections.WORK_SCHEDULES, "name"),
    "holiday": (collections.HOLIDAYS, "name"),
    "task": (collections.TASKS, "title"),
}


class AuditReadRepository:
    """Truy vấn đọc cho màn xem nhật ký; mới nhất trước, `_id` làm khóa phụ để thứ tự ổn định khi trùng thời điểm."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._db = db

    async def search_audit(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        col = self._db[collections.AUDIT_LOGS]
        total = await col.count_documents(query)
        cursor = col.find(query).sort([("created_at", DESCENDING), ("_id", DESCENDING)]).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def search_logins(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        col = self._db[collections.LOGIN_LOGS]
        total = await col.count_documents(query)
        cursor = col.find(query).sort([("logged_in_at", DESCENDING), ("_id", DESCENDING)]).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def employee_names(self, ids: Iterable[str | ObjectId]) -> dict[str, str]:
        """`{id dạng chuỗi: họ tên}` cho các id hợp lệ, một truy vấn cho cả trang (tránh N+1)."""
        return await self._names(collections.EMPLOYEES, "full_name", ids)

    async def resource_names(self, pairs: Iterable[tuple[str, str | None]]) -> dict[tuple[str, str], str]:
        """`{(loại, id): tên}`; mỗi loại tài nguyên một truy vấn (tối đa vài truy vấn cho cả trang)."""
        by_resource: dict[str, set[str]] = {}
        for resource, resource_id in pairs:
            if resource_id and resource in _RESOURCE_NAME_SOURCES:
                by_resource.setdefault(resource, set()).add(resource_id)
        result: dict[tuple[str, str], str] = {}
        for resource, ids in by_resource.items():
            collection, field = _RESOURCE_NAME_SOURCES[resource]
            for found_id, name in (await self._names(collection, field, ids)).items():
                result[(resource, found_id)] = name
        return result

    async def _names(self, collection: str, field: str, ids: Iterable[str | ObjectId]) -> dict[str, str]:
        object_ids: list[ObjectId] = []
        for raw in set(ids):
            try:
                object_ids.append(raw if isinstance(raw, ObjectId) else ObjectId(raw))
            except (InvalidId, TypeError):
                continue  # id lạ (dữ liệu cũ/hệ thống) bỏ qua, không làm hỏng cả trang
        if not object_ids:
            return {}
        docs = await self._db[collection].find({"_id": {"$in": object_ids}}, {field: 1}).to_list(length=len(object_ids))
        return {str(doc["_id"]): doc[field] for doc in docs if doc.get(field)}
