"""Chuyển document `audit_logs`/`login_logs` sang schema trả ra API."""

from collections.abc import Mapping
from typing import Any

from app.features.audit.action_labels import ACTION_LABELS
from app.features.audit.read_schemas import AuditLogOut, LoginLogOut
from app.features.audit.sanitize import redact
from app.shared.object_id import to_str_id


def to_audit_out(
    doc: dict[str, Any], actor_names: Mapping[str, str], resource_names: Mapping[tuple[str, str], str]
) -> AuditLogOut:
    """`actor_names` là `{id: tên}` và `resource_names` là `{(loại, id): tên}`, đã tra trước cho cả trang."""
    actor_id = doc.get("actor_id")
    resource_id = doc.get("resource_id")
    return AuditLogOut(
        id=str(doc["_id"]),
        created_at=doc["created_at"],
        actor_id=actor_id,
        actor_name=actor_names.get(actor_id) if actor_id else None,
        action=doc["action"],
        action_label=ACTION_LABELS.get(doc["action"], doc["action"]),
        resource=doc["resource"],
        resource_id=resource_id,
        resource_name=resource_names.get((doc["resource"], resource_id)) if resource_id else None,
        changes=redact(doc.get("changes") or {}),
    )


def to_login_out(doc: dict[str, Any], user_names: Mapping[str, str]) -> LoginLogOut:
    user_id = to_str_id(doc.get("user_id"))
    return LoginLogOut(
        id=str(doc["_id"]),
        logged_in_at=doc["logged_in_at"],
        email=doc["email"],
        user_id=user_id,
        user_name=user_names.get(user_id) if user_id else None,
        success=bool(doc["success"]),
        reason=doc.get("reason", ""),
        ip=doc.get("ip"),
        user_agent=doc.get("user_agent"),
    )
