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
    collections.WORK_SCHEDULES: [
        IndexModel([("is_active", ASCENDING)], name="ix_is_active"),
    ],
    collections.HOLIDAYS: [
        # Mỗi ngày chỉ có một ngày lễ cho mỗi phạm vi (MVP chỉ có phạm vi `company`).
        IndexModel([("date", ASCENDING), ("scope", ASCENDING)], unique=True, name="uq_date_scope"),
    ],
    collections.LEAVE_REQUESTS: [
        IndexModel(
            [("employee_id", ASCENDING), ("status", ASCENDING), ("from_date", ASCENDING), ("to_date", ASCENDING)],
            name="ix_employee_status_range",
        ),
        IndexModel([("status", ASCENDING), ("from_date", DESCENDING)], name="ix_status_from"),
    ],
    collections.TASKS: [
        IndexModel([("assignee_ids", ASCENDING), ("status", ASCENDING)], name="ix_assignee_status"),
        IndexModel([("due_date", ASCENDING)], name="ix_due_date"),
        IndexModel([("department_id", ASCENDING)], name="ix_department"),
        IndexModel([("creator_id", ASCENDING)], name="ix_creator"),
    ],
    collections.DAILY_CHECKINS: [
        # Một nhân viên chỉ có một xác nhận mỗi ngày mỗi ca; đây là chốt chặn cuối cùng cho tính idempotent.
        IndexModel(
            [("employee_id", ASCENDING), ("business_date", ASCENDING), ("shift_id", ASCENDING)],
            unique=True,
            name="uq_employee_date_shift",
        ),
        IndexModel([("business_date", ASCENDING), ("status", ASCENDING)], name="ix_date_status"),
    ],
    collections.NOTIFICATION_RULES: [
        IndexModel([("code", ASCENDING)], unique=True, name="uq_code"),
    ],
    collections.NOTIFICATION_LOGS: [
        # Chốt chặn cuối cùng chống gửi trùng: Beat chạy lặp hay worker nhận hai lần đều không tạo được hai thông báo (TC07).
        IndexModel([("idempotency_key", ASCENDING)], unique=True, name="uq_idempotency_key"),
        IndexModel([("business_date", ASCENDING), ("status", ASCENDING)], name="ix_date_status"),
        IndexModel([("status", ASCENDING), ("created_at", ASCENDING)], name="ix_status_created"),
        # Phạm vi của quản lý: thông báo gửi cho họ hoặc nhắc tới nhân viên trực tiếp (multikey trên `employee_ids`).
        IndexModel([("recipient_id", ASCENDING), ("business_date", DESCENDING)], name="ix_recipient_date"),
        IndexModel([("employee_ids", ASCENDING), ("business_date", DESCENDING)], name="ix_employees_date"),
    ],
    collections.PASSWORD_RESETS: [
        # Tra token theo băm; unique để hai token không bao giờ trùng băm.
        IndexModel([("token_hash", ASCENDING)], unique=True, name="uq_token_hash"),
        IndexModel([("employee_id", ASCENDING), ("used_at", ASCENDING)], name="ix_employee_used"),
        # TTL: MongoDB tự xóa bản ghi sau `expires_at` (độ trễ dọn tối đa ~60 giây); tính hợp lệ vẫn do truy vấn kiểm tra.
        IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0, name="ttl_expires_at"),
    ],
    collections.LOGIN_LOGS: [
        IndexModel([("user_id", ASCENDING), ("logged_in_at", DESCENDING)], name="ix_user_time"),
        # Màn xem nhật ký đăng nhập (ADMIN): mới nhất trước, lọc theo kết quả hoặc email.
        IndexModel([("logged_in_at", DESCENDING)], name="ix_logged_in_at"),
        IndexModel([("success", ASCENDING), ("logged_in_at", DESCENDING)], name="ix_success_time"),
        IndexModel([("email", ASCENDING), ("logged_in_at", DESCENDING)], name="ix_email_time"),
    ],
    collections.AUDIT_LOGS: [
        IndexModel([("created_at", DESCENDING)], name="ix_created_at"),
        IndexModel([("actor_id", ASCENDING)], name="ix_actor"),
        # Màn xem nhật ký thay đổi (ADMIN): lọc theo hành động, tài nguyên, người thực hiện, luôn sắp mới nhất trước.
        IndexModel([("action", ASCENDING), ("created_at", DESCENDING)], name="ix_action_time"),
        IndexModel([("resource", ASCENDING), ("resource_id", ASCENDING), ("created_at", DESCENDING)], name="ix_resource_time"),
        IndexModel([("actor_id", ASCENDING), ("created_at", DESCENDING)], name="ix_actor_time"),
    ],
}


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Tạo toàn bộ index còn thiếu; gọi một lần lúc khởi động app và trong script seed."""
    for collection_name, models in _INDEXES.items():
        await db[collection_name].create_indexes(models)
