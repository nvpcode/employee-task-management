"""Truy cập collection `employees`. Chỉ chứa thao tác DB, không có quy tắc nghiệp vụ.

Gồm cả các thao tác trạng thái đăng nhập (đếm sai, khóa, đổi mật khẩu) vì tài khoản và hồ sơ đã gộp (spec v1.1).
"""

from collections.abc import Iterable
from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections
from app.features.employees.schemas import EmploymentStatus

MAX_SCAN = 2000  # chặn trên số nhân viên đọc một lần khi tính trạng thái cả nhóm (quy mô MVP: vài trăm người)


class EmployeeRepository:
    """Repository nhân viên; mỗi request tạo một instance gắn với database dùng chung."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.EMPLOYEES]

    async def get_by_id(self, employee_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": employee_id})

    async def get_by_email(self, email: str) -> dict[str, Any] | None:
        """Tìm theo email đã chuẩn hóa chữ thường."""
        return await self._col.find_one({"email": email})

    async def insert(self, document: dict[str, Any]) -> dict[str, Any]:
        """Thêm nhân viên; PyMongo gán `_id` vào chính document rồi trả lại. Có thể ném `DuplicateKeyError`."""
        await self._col.insert_one(document)
        return document

    async def update(self, employee_id: ObjectId, fields: dict[str, Any]) -> dict[str, Any] | None:
        """Cập nhật các trường (`$set`) và trả về document sau khi cập nhật; None nếu không tồn tại."""
        return await self._col.find_one_and_update(
            {"_id": employee_id},
            {"$set": fields},
            return_document=ReturnDocument.AFTER,
        )

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        """Danh sách theo bộ lọc, sắp theo mã nhân viên; trả `(các bản ghi của trang, tổng số khớp)`."""
        total = await self._col.count_documents(query)
        cursor = self._col.find(query).sort("employee_code", ASCENDING).skip(skip).limit(limit)
        return await cursor.to_list(length=limit), total

    async def get_many(self, employee_ids: Iterable[ObjectId]) -> list[dict[str, Any]]:
        """Nạp nhiều nhân viên trong một truy vấn (tránh N+1 khi ghép tên người vào danh sách)."""
        ids = list(employee_ids)
        if not ids:
            return []
        return await self._col.find({"_id": {"$in": ids}}).to_list(length=len(ids))

    async def find_ids_by_manager(self, manager_id: ObjectId) -> list[ObjectId]:
        """Id các nhân viên báo cáo trực tiếp cho một quản lý (phạm vi RBAC một cấp, docs/spec.md §8.2)."""
        docs = await self._col.find({"manager_id": manager_id}, {"_id": 1}).to_list(length=None)
        return [doc["_id"] for doc in docs]

    async def find_many(self, query: dict[str, Any], limit: int = MAX_SCAN) -> list[dict[str, Any]]:
        """Toàn bộ nhân viên khớp bộ lọc theo mã (có chặn trên `limit`), dùng khi cần tính trạng thái cho cả nhóm."""
        return await self._col.find(query).sort("employee_code", ASCENDING).to_list(length=limit)

    async def count_active_in_department(self, department_id: ObjectId) -> int:
        """Số nhân viên đang làm việc trong phòng ban (dùng chặn lưu trữ phòng ban còn người)."""
        return await self._col.count_documents(
            {"department_id": department_id, "status": EmploymentStatus.ACTIVE.value}
        )

    # --- Trạng thái đăng nhập ---

    async def increment_failed_logins(self, employee_id: ObjectId) -> int:
        """Tăng nguyên tử bộ đếm đăng nhập sai và trả giá trị mới (an toàn khi nhiều request song song)."""
        doc = await self._col.find_one_and_update(
            {"_id": employee_id},
            {"$inc": {"failed_login_attempts": 1}},
            return_document=ReturnDocument.AFTER,
        )
        return int(doc["failed_login_attempts"]) if doc else 0

    async def lock_account(self, employee_id: ObjectId, locked_until: datetime) -> None:
        """Khóa tạm tới `locked_until` và đặt lại bộ đếm để sau khi hết khóa đếm lại từ đầu."""
        await self._col.update_one(
            {"_id": employee_id},
            {"$set": {"locked_until": locked_until, "failed_login_attempts": 0}},
        )

    async def reset_login_state(self, employee_id: ObjectId) -> None:
        """Xóa bộ đếm sai và trạng thái khóa sau lần đăng nhập thành công."""
        await self._col.update_one(
            {"_id": employee_id},
            {"$set": {"failed_login_attempts": 0, "locked_until": None}},
        )

    async def set_password_hash(self, employee_id: ObjectId, password_hash: str) -> None:
        """Băm lại mật khẩu bằng tham số mới (rehash), không đổi phiên hay cờ đổi mật khẩu."""
        await self._col.update_one({"_id": employee_id}, {"$set": {"password_hash": password_hash}})

    async def update_password(
        self, employee_id: ObjectId, password_hash: str, now: datetime
    ) -> dict[str, Any] | None:
        """Đặt mật khẩu mới, bỏ cờ buộc đổi và tăng `token_version` để thu hồi mọi phiên cũ."""
        return await self._col.find_one_and_update(
            {"_id": employee_id},
            {
                "$set": {"password_hash": password_hash, "must_change_password": False, "updated_at": now},
                "$inc": {"token_version": 1},
            },
            return_document=ReturnDocument.AFTER,
        )
