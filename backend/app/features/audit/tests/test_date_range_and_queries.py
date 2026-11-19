"""Test đổi ngày nghiệp vụ sang khoảng UTC và dựng bộ lọc Mongo."""

from datetime import date, datetime, timezone

import pytest
from bson import ObjectId

from app.core.errors import AppError
from app.features.audit.date_range import utc_range
from app.features.audit.queries import build_audit_query, build_login_query
from app.features.audit.read_schemas import AuditLogFilter, LoginLogFilter

TZ = "Asia/Ho_Chi_Minh"  # UTC+7, không có giờ mùa hè


def test_from_date_starts_at_vietnam_midnight() -> None:
    bounds = utc_range(date(2026, 11, 17), None, TZ)
    assert bounds == {"$gte": datetime(2026, 11, 16, 17, 0, tzinfo=timezone.utc)}


def test_to_date_is_inclusive_whole_day() -> None:
    bounds = utc_range(None, date(2026, 11, 17), TZ)
    assert bounds == {"$lt": datetime(2026, 11, 17, 17, 0, tzinfo=timezone.utc)}  # 00:00 ngày 18/11 giờ VN


def test_late_evening_record_belongs_to_its_business_day() -> None:
    bounds = utc_range(date(2026, 11, 17), date(2026, 11, 17), TZ)
    evening = datetime(2026, 11, 17, 16, 30, tzinfo=timezone.utc)  # 23:30 ngày 17/11 giờ VN
    next_day = datetime(2026, 11, 17, 17, 30, tzinfo=timezone.utc)  # 00:30 ngày 18/11 giờ VN
    assert bounds["$gte"] <= evening < bounds["$lt"]
    assert not next_day < bounds["$lt"]


def test_no_dates_gives_empty_bounds() -> None:
    assert utc_range(None, None, TZ) == {}


def test_reversed_range_is_rejected() -> None:
    with pytest.raises(AppError) as exc_info:
        utc_range(date(2026, 11, 18), date(2026, 11, 17), TZ)
    assert exc_info.value.status_code == 422


def test_audit_query_uses_string_ids_and_created_at() -> None:
    actor = str(ObjectId())
    query = build_audit_query(
        AuditLogFilter(actor_id=actor, action="leave.approve", resource="leave", from_date=date(2026, 11, 17)), TZ
    )
    assert query["actor_id"] == actor  # audit lưu actor_id dạng chuỗi
    assert query["action"] == "leave.approve"
    assert query["resource"] == "leave"
    assert "$gte" in query["created_at"]
    assert "resource_id" not in query


def test_empty_audit_filter_matches_everything() -> None:
    assert build_audit_query(AuditLogFilter(), TZ) == {}


def test_login_query_escapes_email_and_converts_user_id() -> None:
    user_id = ObjectId()
    query = build_login_query(LoginLogFilter(email="a.b+c@x.com", user_id=str(user_id), success=False), TZ)
    assert query["email"] == {"$regex": r"a\.b\+c@x\.com", "$options": "i"}
    assert query["user_id"] == user_id
    assert query["success"] is False


def test_login_query_keeps_success_true_and_ignores_blank_email() -> None:
    query = build_login_query(LoginLogFilter(email="  ", success=True), TZ)
    assert query == {"success": True}
