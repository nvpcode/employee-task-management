"""Chuyển dữ liệu check-in sang schema trả ra API và dựng snapshot task (docs/spec.md §7.4)."""

from typing import Any

from app.features.checkins.schemas import (
    CheckinOut,
    SnapshotChecklistItem,
    SnapshotTask,
    StatusSummary,
    TeamStatusItem,
    CheckinStatus,
)
from app.features.checkins.status_resolver import ResolvedStatus
from app.shared.object_id import to_str_id


def build_task_snapshot(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Chụp các task đang có hiệu lực tại thời điểm xác nhận. Lưu bản sao nên báo cáo lịch sử không đổi khi task bị sửa về sau."""
    return [
        {
            "task_id": task["_id"],
            "title": task["title"],
            "status": task["status"],
            "priority": task["priority"],
            "due_date": task.get("due_date"),
            "checklist": [
                {"title": item["title"], "done": item["done"]} for item in task.get("checklist_items", [])
            ],
        }
        for task in tasks
    ]


def to_checkin_out(doc: dict[str, Any], employee_name: str | None) -> CheckinOut:
    """Dựng `CheckinOut` từ bản ghi xác nhận."""
    return CheckinOut(
        id=str(doc["_id"]),
        employee_id=str(doc["employee_id"]),
        employee_name=employee_name,
        business_date=doc["business_date"],
        status=doc["status"],
        confirmed_at=doc["confirmed_at"],
        deadline_at=doc["deadline_at"],
        note=doc.get("note"),
        tasks=[
            SnapshotTask(
                task_id=str(item["task_id"]),
                title=item["title"],
                status=item["status"],
                priority=item["priority"],
                due_date=item.get("due_date"),
                checklist=[SnapshotChecklistItem(**check) for check in item.get("checklist", [])],
            )
            for item in doc.get("task_snapshot", [])
        ],
    )


def to_team_status_item(resolved: ResolvedStatus) -> TeamStatusItem:
    """Dựng một dòng trạng thái cả nhóm từ kết quả suy ra."""
    employee = resolved.employee
    return TeamStatusItem(
        employee_id=str(employee["_id"]),
        employee_code=employee["employee_code"],
        full_name=employee["full_name"],
        department_id=to_str_id(employee.get("department_id")),
        status=resolved.resolution.status,
        exempt_reason=resolved.resolution.exempt_reason,
        is_overdue=resolved.resolution.is_overdue,
        confirmed_at=resolved.checkin["confirmed_at"] if resolved.checkin else None,
        deadline_at=resolved.deadline_at,
    )


def summarize(statuses: list[CheckinStatus]) -> StatusSummary:
    """Tổng hợp số lượng theo trạng thái. Tỷ lệ đúng giờ = on_time / required, không tính `exempt` vào mẫu số (spec §10.1)."""
    count = {status: statuses.count(status) for status in CheckinStatus}
    required = len(statuses) - count[CheckinStatus.EXEMPT]
    on_time = count[CheckinStatus.ON_TIME]
    return StatusSummary(
        total=len(statuses),
        not_checked_in=count[CheckinStatus.NOT_CHECKED_IN],
        on_time=on_time,
        late=count[CheckinStatus.LATE],
        exempt=count[CheckinStatus.EXEMPT],
        required=required,
        on_time_rate=round(on_time / required, 4) if required else None,
    )
