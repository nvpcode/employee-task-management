"""Dựng bộ lọc MongoDB cho nhật ký thay đổi và nhật ký đăng nhập (hàm thuần, dễ test)."""

import re
from typing import Any

from bson import ObjectId

from app.features.audit.date_range import utc_range
from app.features.audit.read_schemas import AuditLogFilter, LoginLogFilter


def build_audit_query(filters: AuditLogFilter, tz_name: str) -> dict[str, Any]:
    """`actor_id` và `resource_id` được lưu dạng chuỗi trong `audit_logs`, nên so khớp chuỗi."""
    query: dict[str, Any] = {}
    for field in ("actor_id", "action", "resource", "resource_id"):
        value = getattr(filters, field)
        if value:
            query[field] = value
    bounds = utc_range(filters.from_date, filters.to_date, tz_name)
    if bounds:
        query["created_at"] = bounds
    return query


def build_login_query(filters: LoginLogFilter, tz_name: str) -> dict[str, Any]:
    """`login_logs.user_id` là ObjectId; email lọc theo chuỗi con (đã escape để không bị hiểu là regex)."""
    query: dict[str, Any] = {}
    if filters.email and filters.email.strip():
        query["email"] = {"$regex": re.escape(filters.email.strip()), "$options": "i"}
    if filters.user_id:
        query["user_id"] = ObjectId(filters.user_id)
    if filters.success is not None:
        query["success"] = filters.success
    bounds = utc_range(filters.from_date, filters.to_date, tz_name)
    if bounds:
        query["logged_in_at"] = bounds
    return query
