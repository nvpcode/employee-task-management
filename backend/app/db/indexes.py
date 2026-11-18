"""Khai báo và tạo index/unique cho các collection (docs/spec.md §7.1, §7.4).

`create_indexes` idempotent: chạy lại mỗi lần khởi động không tạo trùng. Khi cần thay đổi index
đã tồn tại (đổi khóa/unique), thêm bước migration có version riêng thay vì sửa tại đây.
"""

from pymongo import ASCENDING, DESCENDING, IndexModel
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections

_INDEXES: dict[str, list[IndexModel]] = {
    collections.EMPLOYEES: [
        IndexModel([("email", ASCENDING)], unique=True, name="uq_email"),
        IndexModel([("employee_code", ASCENDING)], unique=True, name="uq_employee_code"),
        IndexModel([("department_id", ASCENDING), ("status", ASCENDING)], name="ix_department_status"),
        IndexModel([("manager_id", ASCENDING)], name="ix_manager"),
        IndexModel([("role", ASCENDING)], name="ix_role"),
    ],
    collections.DEPARTMENTS: [
        IndexModel([("code", ASCENDING)], unique=True, name="uq_code"),
    ],
    collections.LOGIN_LOGS: [
        IndexModel([("user_id", ASCENDING), ("logged_in_at", DESCENDING)], name="ix_user_time"),
    ],
    collections.AUDIT_LOGS: [
        IndexModel([("created_at", DESCENDING)], name="ix_created_at"),
        IndexModel([("actor_id", ASCENDING)], name="ix_actor"),
    ],
}


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Tạo toàn bộ index còn thiếu; gọi một lần lúc khởi động app và trong script seed."""
    for collection_name, models in _INDEXES.items():
        await db[collection_name].create_indexes(models)
