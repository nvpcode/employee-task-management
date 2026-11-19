"""Dựng bộ lọc MongoDB cho báo cáo. Hàm thuần: phạm vi quyền luôn được AND vào, người dùng không thể nới ra (TC14)."""

from datetime import date
from typing import Any

from bson import ObjectId

from app.features.employees.queries import build_employee_query
from app.features.employees.schemas import EmploymentStatus


def build_report_employee_query(
    *,
    visible_employee_ids: list[ObjectId] | None,
    department_id: ObjectId | None = None,
    manager_id: ObjectId | None = None,
    employee_id: ObjectId | None = None,
) -> dict[str, Any] | None:
    """Bộ lọc nhân viên đang làm việc trong phạm vi báo cáo; None nếu chắc chắn rỗng (lọc người ngoài phạm vi quyền).

    Tham số:
        visible_employee_ids: phạm vi người gọi được xem; None là toàn công ty (HR/ADMIN).
    """
    query = build_employee_query(
        department_id=department_id, manager_id=manager_id, status=EmploymentStatus.ACTIVE.value
    )
    if employee_id is not None:
        if visible_employee_ids is not None and employee_id not in visible_employee_ids:
            return None
        query["_id"] = employee_id
    elif visible_employee_ids is not None:
        query["_id"] = {"$in": visible_employee_ids}
    return query


def build_task_report_query(
    *,
    visible_employee_ids: list[ObjectId] | None,
    assignee_id: ObjectId | None = None,
    department_id: ObjectId | None = None,
    status: str | None = None,
    due_from: date | None = None,
    due_to: date | None = None,
) -> dict[str, Any] | None:
    """Bộ lọc task cho báo cáo; None nếu chắc chắn rỗng.

    Phạm vi của MANAGER là task có ít nhất một người phụ trách thuộc nhóm trực tiếp (kể cả mình), KHÔNG tính task do mình
    tạo mà giao cho người ngoài nhóm: báo cáo này nói về tải việc của nhóm, và như vậy không rò việc của người khác.
    """
    clauses: list[dict[str, Any]] = []
    if assignee_id is not None:
        if visible_employee_ids is not None and assignee_id not in visible_employee_ids:
            return None
        clauses.append({"assignee_ids": assignee_id})
    elif visible_employee_ids is not None:
        clauses.append({"assignee_ids": {"$in": visible_employee_ids}})
    if department_id is not None:
        clauses.append({"department_id": department_id})
    if status is not None:
        clauses.append({"status": status})
    due_range: dict[str, str] = {}
    if due_from is not None:
        due_range["$gte"] = due_from.isoformat()
    if due_to is not None:
        due_range["$lte"] = due_to.isoformat()
    if due_range:
        clauses.append({"due_date": due_range})
    return {"$and": clauses} if clauses else {}
