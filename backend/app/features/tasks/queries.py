"""Dựng bộ lọc MongoDB cho danh sách task và truy vấn task có hiệu lực trong ngày. Hàm thuần, test không cần DB."""

import re
from typing import Any

from bson import ObjectId

from app.core.roles import HR_ROLES, Role
from app.features.tasks.schemas import OPEN_STATUSES

_OPEN_STATUS_VALUES = [status.value for status in OPEN_STATUSES]


def build_scope_clause(role: Role, actor_id: ObjectId, team_ids: list[ObjectId]) -> dict[str, Any]:
    """Điều kiện giới hạn theo phạm vi quyền (khớp `permissions.can_view_task`). HR/ADMIN không giới hạn."""
    if role in HR_ROLES:
        return {}
    if role == Role.MANAGER:
        return {"$or": [{"creator_id": actor_id}, {"assignee_ids": {"$in": team_ids}}]}
    return {"$or": [{"creator_id": actor_id}, {"assignee_ids": actor_id}]}


def build_task_query(
    *,
    scope_clause: dict[str, Any],
    today_iso: str,
    assignee_id: ObjectId | None = None,
    department_id: ObjectId | None = None,
    status: str | None = None,
    priority: str | None = None,
    overdue: bool | None = None,
    text: str | None = None,
) -> dict[str, Any]:
    """Ghép điều kiện phạm vi + bộ lọc người dùng bằng `$and` (mỗi mệnh đề độc lập, không ghi đè nhau)."""
    clauses: list[dict[str, Any]] = [scope_clause] if scope_clause else []
    if assignee_id is not None:
        clauses.append({"assignee_ids": assignee_id})
    if department_id is not None:
        clauses.append({"department_id": department_id})
    if status is not None:
        clauses.append({"status": status})
    if priority is not None:
        clauses.append({"priority": priority})
    if overdue is True:
        clauses.append({"status": {"$in": _OPEN_STATUS_VALUES}, "due_date": {"$lt": today_iso, "$ne": None}})
    if text and text.strip():
        # re.escape để ký tự đặc biệt người dùng gõ không bị hiểu thành regex.
        clauses.append({"title": {"$regex": re.escape(text.strip()), "$options": "i"}})
    return {"$and": clauses} if clauses else {}


def build_in_effect_query(employee_id: ObjectId, iso_date: str) -> dict[str, Any]:
    """Task đang có hiệu lực của một nhân viên trong ngày: được giao, còn phải làm, và đã tới ngày bắt đầu (nếu có).

    Task quá hạn mà chưa xong vẫn có hiệu lực (vẫn phải làm), được đánh dấu quá hạn ở giao diện.
    """
    return {
        "assignee_ids": employee_id,
        "status": {"$in": _OPEN_STATUS_VALUES},
        # `start_date: None` khớp cả trường rỗng lẫn trường không tồn tại.
        "$or": [{"start_date": None}, {"start_date": {"$lte": iso_date}}],
    }
