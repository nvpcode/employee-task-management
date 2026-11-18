"""Dựng bộ lọc MongoDB cho danh sách nhân viên. Hàm thuần để kiểm thử mà không cần DB."""

import re
from typing import Any

from bson import ObjectId


def build_employee_query(
    *,
    department_id: ObjectId | None = None,
    manager_id: ObjectId | None = None,
    status: str | None = None,
    text: str | None = None,
) -> dict[str, Any]:
    """Ghép các điều kiện lọc (AND). `text` tìm không phân biệt hoa thường trong họ tên, email, mã nhân viên."""
    query: dict[str, Any] = {}
    if department_id is not None:
        query["department_id"] = department_id
    if manager_id is not None:
        query["manager_id"] = manager_id
    if status is not None:
        query["status"] = status
    if text and text.strip():
        # re.escape để ký tự đặc biệt người dùng gõ không bị hiểu thành regex (tránh lỗi và ReDoS).
        pattern = re.escape(text.strip())
        query["$or"] = [
            {"full_name": {"$regex": pattern, "$options": "i"}},
            {"email": {"$regex": pattern, "$options": "i"}},
            {"employee_code": {"$regex": pattern, "$options": "i"}},
        ]
    return query
