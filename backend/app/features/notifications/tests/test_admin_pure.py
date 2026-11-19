"""Test hàm thuần của quản trị thông báo: phân quyền theo vai trò, dựng bộ lọc, kiểm tra giờ, diff quy tắc, lời giải thích lỗi, mapper."""

from datetime import date

import pytest
from bson import ObjectId
from pydantic import ValidationError

from app.core.roles import Role
from app.features.notifications.admin_queries import WAITING_STATUSES, build_log_query, summarize
from app.features.notifications.admin_schemas import NotificationListQuery, NotificationSummaryQuery, RuleUpdate, StatusFilter
from app.features.notifications.error_text import MAX_DETAIL_LENGTH, describe_error, truncate_detail
from app.features.notifications.mappers import MAX_PEOPLE_SHOWN, people_in, to_notification_out, to_rule_out
from app.features.notifications.permissions import can_manage, can_view_logs
from app.features.notifications.rule_changes import diff_rule
from app.features.notifications.tests.admin_fakes import make_log, make_person, make_rule

# --- phân quyền ---


@pytest.mark.parametrize(("role", "can_view", "can_edit"), [
    (Role.ADMIN, True, True),
    (Role.MANAGER, True, False),
    (Role.HR, False, False),
    (Role.EMPLOYEE, False, False),
])
def test_role_permissions(role: Role, can_view: bool, can_edit: bool) -> None:
    assert can_view_logs(role) is can_view
    assert can_manage(role) is can_edit


# --- bộ lọc ---


def test_query_unrestricted_for_admin_without_filters() -> None:
    assert build_log_query(visible_employee_ids=None) == {}


def test_query_manager_scope_covers_recipient_and_mentioned_people() -> None:
    mine, report = ObjectId(), ObjectId()
    query = build_log_query(visible_employee_ids=[mine, report])
    assert query == {"$or": [{"recipient_id": {"$in": [mine, report]}}, {"employee_ids": {"$in": [mine, report]}}]}


def test_query_employee_outside_scope_returns_none() -> None:
    assert build_log_query(visible_employee_ids=[ObjectId()], employee_id=ObjectId()) is None


def test_query_employee_inside_scope_combines_with_and() -> None:
    mine, report = ObjectId(), ObjectId()
    query = build_log_query(visible_employee_ids=[mine, report], employee_id=report)
    assert query is not None and len(query["$and"]) == 2


def test_query_status_dates_and_waiting_group() -> None:
    query = build_log_query(visible_employee_ids=None, status=StatusFilter.FAILED, from_date=date(2026, 11, 1), to_date=date(2026, 11, 30))
    assert query == {"$and": [{"status": "failed"}, {"business_date": {"$gte": "2026-11-01", "$lte": "2026-11-30"}}]}
    waiting = build_log_query(visible_employee_ids=None, status=StatusFilter.WAITING)
    assert waiting == {"status": {"$in": list(WAITING_STATUSES)}}


def test_query_admin_filter_by_employee_has_no_scope_clause() -> None:
    target = ObjectId()
    query = build_log_query(visible_employee_ids=None, employee_id=target)
    assert query == {"$or": [{"recipient_id": target}, {"employee_ids": target}]}


def test_summarize_groups_statuses() -> None:
    result = summarize({"sent": 5, "failed": 2, "cancelled": 1, "pending": 1, "sending": 1, "retrying": 2})
    assert (result.total, result.sent, result.failed, result.cancelled, result.waiting, result.needs_manual) == (12, 5, 2, 1, 4, 2)
    assert summarize({}).total == 0


# --- schema ---


@pytest.mark.parametrize("value", ["09:05", "00:00", "23:59", "9:05"])
def test_rule_update_accepts_valid_time_and_normalizes(value: str) -> None:
    assert RuleUpdate(time=value).time == value.zfill(5)


@pytest.mark.parametrize("value", ["24:00", "09:60", "abc", "0905", "", "9.05"])
def test_rule_update_rejects_invalid_time(value: str) -> None:
    with pytest.raises(ValidationError):
        RuleUpdate(time=value)


def test_rule_update_requires_some_change() -> None:
    with pytest.raises(ValidationError):
        RuleUpdate()
    assert RuleUpdate(enabled=False).enabled is False


@pytest.mark.parametrize("field", ["code", "level", "recipient_policy"])
def test_rule_update_rejects_immutable_fields(field: str) -> None:
    with pytest.raises(ValidationError):
        RuleUpdate.model_validate({"enabled": True, field: "x"})


def test_date_range_must_not_be_reversed_or_too_long() -> None:
    with pytest.raises(ValidationError):
        NotificationListQuery(from_date=date(2026, 11, 2), to_date=date(2026, 11, 1))
    with pytest.raises(ValidationError):
        NotificationSummaryQuery(from_date=date(2024, 1, 1), to_date=date(2026, 1, 1))
    assert NotificationSummaryQuery(from_date=date(2026, 11, 1), to_date=date(2026, 11, 1)).from_date


def test_list_query_rejects_bad_status_and_employee_id() -> None:
    with pytest.raises(ValidationError):
        NotificationListQuery(status="bogus")  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        NotificationListQuery(employee_id="not-an-id")


# --- diff quy tắc ---


def test_diff_rule_only_reports_real_changes() -> None:
    rule = make_rule("DAILY_REMINDER_1", 1, enabled=True, time="09:05")
    assert diff_rule(rule, RuleUpdate(enabled=True, time="09:05")) == {}
    assert diff_rule(rule, RuleUpdate(time="09:10")) == {"time": {"from": "09:05", "to": "09:10"}}
    assert diff_rule(rule, RuleUpdate(enabled=False, time="09:10")) == {
        "enabled": {"from": True, "to": False},
        "time": {"from": "09:05", "to": "09:10"},
    }


# --- lời giải thích lỗi ---


def test_describe_error_hides_raw_server_text() -> None:
    raw = "SMTPAuthenticationError: (535, b'5.7.8 Username and Password not accepted. smtp.secret-host.internal')"
    text = describe_error("failed", raw)
    assert text is not None and "secret-host" not in text and "535" not in text
    assert "từ chối tài khoản" in text


def test_describe_error_exhausted_and_fallback_and_empty() -> None:
    assert "hết số lần thử" in (describe_error("failed", "Hết số lần thử (5): TimeoutError: timed out") or "")
    assert describe_error("failed", "điều gì đó lạ") == "Gửi email không thành công."
    assert describe_error("failed", None) is None
    assert describe_error("failed", "") is None


def test_describe_error_keeps_system_reason_for_cancelled() -> None:
    reason = "Đã xác nhận hoặc được miễn trừ trước khi gửi."
    assert describe_error("cancelled", reason) == reason


def test_truncate_detail() -> None:
    assert truncate_detail(None) is None
    assert truncate_detail("ngắn") == "ngắn"
    assert len(truncate_detail("x" * 1000) or "") == MAX_DETAIL_LENGTH


# --- mapper ---


def test_mapper_names_error_and_retry_flag_for_admin() -> None:
    recipient = make_person("Lan")
    log = make_log(recipient, status="failed", last_error="SMTPRecipientsRefused: {'x@y': (550, b'no user')}", attempts=1)
    out = to_notification_out(log, {recipient["_id"]: "Lan"}, is_admin=True)
    assert out.recipient_name == "Lan" and out.employees[0].name == "Lan" and out.employee_count == 1
    assert out.can_retry is True
    assert out.technical_detail is not None and "SMTPRecipientsRefused" in out.technical_detail
    assert out.error_message is not None and "550" not in out.error_message


def test_mapper_hides_technical_detail_and_retry_from_manager() -> None:
    recipient = make_person("Lan")
    log = make_log(recipient, status="failed", last_error="OSError: boom")
    out = to_notification_out(log, {}, is_admin=False)
    assert out.technical_detail is None and out.can_retry is False and out.recipient_name is None
    assert out.error_message


def test_mapper_sent_has_message_id_and_no_retry() -> None:
    recipient = make_person("Lan")
    out = to_notification_out(make_log(recipient), {recipient["_id"]: "Lan"}, is_admin=True)
    assert out.provider_message_id == "<msg-1@test>" and out.sent_at is not None and out.can_retry is False
    assert out.error_message is None


def test_mapper_caps_people_list_but_keeps_count() -> None:
    manager = make_person("Quản lý")
    members = [make_person(f"NV{i}") for i in range(MAX_PEOPLE_SHOWN + 5)]
    log = make_log(manager, members)
    out = to_notification_out(log, {}, is_admin=False)
    assert len(out.employees) == MAX_PEOPLE_SHOWN and out.employee_count == MAX_PEOPLE_SHOWN + 5
    assert len(people_in([log])) == MAX_PEOPLE_SHOWN + 1  # người nhận + phần được hiển thị


def test_rule_mapper_adds_label() -> None:
    out = to_rule_out(make_rule("MANAGER_ESCALATION", 3, enabled=False, time="09:30", policy="manager"))
    assert out.label == "Báo quản lý" and out.enabled is False and out.time == "09:30" and out.updated_at is None
