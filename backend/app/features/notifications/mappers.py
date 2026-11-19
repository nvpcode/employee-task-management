"""Chuyển document MongoDB của nhật ký gửi và quy tắc nhắc sang schema trả ra API."""

from collections.abc import Mapping
from typing import Any

from bson import ObjectId

from app.features.notifications.admin_schemas import NotificationOut, PersonRef, RuleOut
from app.features.notifications.error_text import describe_error, truncate_detail
from app.features.notifications.rule_changes import rule_description, rule_label
from app.features.notifications.schemas import LogStatus

MAX_PEOPLE_SHOWN = 20  # thư tổng hợp có thể liệt kê rất nhiều người; chỉ trả đủ để hiển thị, kèm tổng số


def to_notification_out(
    doc: dict[str, Any], names: Mapping[ObjectId, str], *, is_admin: bool
) -> NotificationOut:
    """Dựng `NotificationOut`.

    `names` là `{employee_id: họ tên}` đã tra một lần cho cả trang. Thông điệp lỗi gốc chỉ trả cho ADMIN (`is_admin`);
    quản lý chỉ nhận lời giải thích đã lọc.
    """
    people = doc.get("employee_ids", [])
    status = LogStatus(doc["status"])
    last_error = doc.get("last_error")
    return NotificationOut(
        id=str(doc["_id"]),
        rule_code=doc["rule_code"],
        rule_label=rule_label(doc["rule_code"]),
        level=doc["level"],
        business_date=doc["business_date"],
        status=status,
        recipient_id=str(doc["recipient_id"]),
        recipient_name=names.get(doc["recipient_id"]),
        recipient_email=doc["recipient_email"],
        employees=[PersonRef(id=str(person), name=names.get(person)) for person in people[:MAX_PEOPLE_SHOWN]],
        employee_count=len(people),
        attempts=doc.get("attempts", 0),
        error_message=describe_error(status.value, last_error),
        technical_detail=truncate_detail(last_error) if is_admin and status != LogStatus.CANCELLED else None,
        sent_at=doc.get("sent_at"),
        provider_message_id=doc.get("provider_message_id"),
        next_retry_at=doc.get("next_retry_at"),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
        can_retry=is_admin and status == LogStatus.FAILED,
    )


def people_in(docs: list[dict[str, Any]]) -> set[ObjectId]:
    """Mọi id nhân viên cần tra tên cho một trang (người nhận và người được nhắc tới, chỉ phần sẽ hiển thị)."""
    ids: set[ObjectId] = set()
    for doc in docs:
        ids.add(doc["recipient_id"])
        ids.update(doc.get("employee_ids", [])[:MAX_PEOPLE_SHOWN])
    return ids


def to_rule_out(doc: dict[str, Any]) -> RuleOut:
    return RuleOut(
        code=doc["code"],
        label=rule_label(doc["code"]),
        description=rule_description(doc["code"]),
        enabled=doc["enabled"],
        time=doc["time"],
        level=doc["level"],
        recipient_policy=doc["recipient_policy"],
        updated_at=doc.get("updated_at"),
    )
