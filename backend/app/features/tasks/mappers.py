"""Chuyển document MongoDB của task sang schema trả ra API và các quy tắc hiển thị thuần."""

from typing import Any

from bson import ObjectId

from app.features.tasks.schemas import OPEN_STATUSES, AssigneeOut, ChecklistItemOut, TaskOut
from app.shared.object_id import to_str_id


def is_overdue(doc: dict[str, Any], today_iso: str) -> bool:
    """Task còn phải làm (todo/in_progress/blocked) và có hạn trước ngày nghiệp vụ hôm nay."""
    due_date = doc.get("due_date")
    return bool(due_date) and doc["status"] in {status.value for status in OPEN_STATUSES} and due_date < today_iso


def to_task_out(doc: dict[str, Any], names: dict[ObjectId, str], today_iso: str) -> TaskOut:
    """Dựng `TaskOut`. `names` là bảng `{employee_id: họ tên}` đã tra trước để không phải truy vấn từng người."""
    assignees = [
        AssigneeOut(id=str(employee_id), full_name=names.get(employee_id, "(không rõ)"))
        for employee_id in doc.get("assignee_ids", [])
    ]
    return TaskOut(
        id=str(doc["_id"]),
        title=doc["title"],
        description=doc.get("description"),
        creator_id=str(doc["creator_id"]),
        creator_name=names.get(doc["creator_id"]),
        assignees=assignees,
        department_id=to_str_id(doc.get("department_id")),
        priority=doc["priority"],
        status=doc["status"],
        start_date=doc.get("start_date"),
        due_date=doc.get("due_date"),
        is_overdue=is_overdue(doc, today_iso),
        labels=doc.get("labels", []),
        checklist=[ChecklistItemOut(**item) for item in doc.get("checklist_items", [])],
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


def task_people_ids(docs: list[dict[str, Any]]) -> set[ObjectId]:
    """Mọi id nhân viên xuất hiện trong danh sách task (người tạo + người phụ trách) để tra tên một lượt."""
    ids: set[ObjectId] = set()
    for doc in docs:
        ids.add(doc["creator_id"])
        ids.update(doc.get("assignee_ids", []))
    return ids
