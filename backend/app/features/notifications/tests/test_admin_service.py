"""Test service quản trị thông báo bằng bản giả: phạm vi theo vai trò, gửi lại chỉ với `failed`, sửa quy tắc kèm audit."""

import pytest
from bson import ObjectId

from app.core.errors import AppError
from app.core.roles import Role
from app.features.audit import actions as audit_actions
from app.features.notifications.admin_schemas import NotificationListQuery, NotificationSummaryQuery, RuleUpdate
from app.features.notifications.tests.admin_fakes import (
    build_service,
    make_log,
    make_person,
    make_rule,
    make_user,
)
from app.shared.pagination import PageParams

PARAMS = PageParams()


async def expect_error(coro, status_code: int) -> AppError:  # type: ignore[no-untyped-def]
    with pytest.raises(AppError) as info:
        await coro
    assert info.value.status_code == status_code
    return info.value


# --- phân quyền theo vai trò ---


@pytest.mark.parametrize("role", [Role.HR, Role.EMPLOYEE])
async def test_other_roles_cannot_view(role: Role) -> None:
    service, *_ = build_service()
    actor = make_user(role)
    await expect_error(service.list_logs(actor, NotificationListQuery(), PARAMS), 403)
    await expect_error(service.summary(actor, NotificationSummaryQuery()), 403)


async def test_manager_cannot_manage() -> None:
    service, *_ = build_service([make_log(make_person("A"), status="failed")], rules=[make_rule("DAILY_REMINDER_1", 1)])
    manager = make_user(Role.MANAGER)
    await expect_error(service.retry(manager, str(ObjectId())), 403)
    await expect_error(service.list_rules(manager), 403)
    await expect_error(service.update_rule(manager, "DAILY_REMINDER_1", RuleUpdate(enabled=False)), 403)


# --- phạm vi ---


async def test_admin_list_has_no_scope_filter_and_sees_technical_detail() -> None:
    person = make_person("Lan")
    log = make_log(person, status="failed", last_error="OSError: x")
    service, logs, *_ = build_service([log], [person])
    page = await service.list_logs(make_user(Role.ADMIN), NotificationListQuery(), PARAMS)
    assert logs.last_query == {}
    assert page.total == 1 and page.items[0].can_retry and page.items[0].technical_detail


async def test_manager_list_is_scoped_to_self_and_direct_reports() -> None:
    manager_user = make_user(Role.MANAGER)
    manager_id = ObjectId(manager_user.id)
    report = make_person("Báo cáo trực tiếp", manager_id=manager_id)
    stranger = make_person("Người lạ")
    service, logs, *_ = build_service([make_log(report), make_log(stranger)], [report, stranger])

    page = await service.list_logs(manager_user, NotificationListQuery(), PARAMS)
    assert logs.last_query is not None
    visible = logs.last_query["$or"][0]["recipient_id"]["$in"]
    assert set(visible) == {manager_id, report["_id"]}  # có người lạ KHÔNG nằm trong phạm vi
    assert all(not item.can_retry and item.technical_detail is None for item in page.items)


async def test_manager_filtering_employee_outside_scope_gets_empty_page() -> None:
    service, logs, *_ = build_service([make_log(make_person("A"))])
    manager = make_user(Role.MANAGER)
    page = await service.list_logs(manager, NotificationListQuery(employee_id=str(ObjectId())), PARAMS)
    assert page.items == [] and page.total == 0 and logs.last_query is None


async def test_summary_counts_by_status() -> None:
    person = make_person("A")
    logs = [make_log(person), make_log(person, status="failed"), make_log(person, status="pending"), make_log(person, status="retrying")]
    service, *_ = build_service(logs, [person])
    result = await service.summary(make_user(Role.ADMIN), NotificationSummaryQuery())
    assert (result.total, result.sent, result.failed, result.waiting, result.needs_manual) == (4, 1, 1, 2, 1)


# --- gửi lại ---


async def test_retry_resets_failed_notification_and_audits() -> None:
    person = make_person("Lan")
    log = make_log(person, status="failed", last_error="OSError: x", attempts=5)
    service, logs, _, audit = build_service([log], [person])
    admin = make_user(Role.ADMIN)

    out = await service.retry(admin, str(log["_id"]))

    stored = logs.docs[log["_id"]]
    assert (stored["status"], stored["attempts"], stored["last_error"]) == ("pending", 0, None)
    assert out.status == "pending" and out.error_message is None and out.can_retry is False
    assert len(audit.records) == 1
    record = audit.records[0]
    assert record["action"] == audit_actions.NOTIFICATION_RETRY and record["actor_id"] == admin.id
    assert record["changes"]["attempts"] == {"from": 5, "to": 0}


@pytest.mark.parametrize("status", ["sent", "cancelled", "pending", "sending", "retrying"])
async def test_retry_rejects_non_failed_with_409_and_no_audit(status: str) -> None:
    person = make_person("Lan")
    log = make_log(person, status=status)
    service, logs, _, audit = build_service([log], [person])
    await expect_error(service.retry(make_user(Role.ADMIN), str(log["_id"])), 409)
    assert logs.docs[log["_id"]]["status"] == status and audit.records == []


async def test_retry_second_click_gets_409() -> None:
    person = make_person("Lan")
    log = make_log(person, status="failed")
    service, *_ = build_service([log], [person])
    admin = make_user(Role.ADMIN)
    await service.retry(admin, str(log["_id"]))
    await expect_error(service.retry(admin, str(log["_id"])), 409)


@pytest.mark.parametrize("bad_id", [str(ObjectId()), "khong-phai-id"])
async def test_retry_unknown_or_malformed_id_is_404(bad_id: str) -> None:
    service, *_ = build_service()
    await expect_error(service.retry(make_user(Role.ADMIN), bad_id), 404)


# --- quy tắc nhắc ---


def rules_fixture() -> list[dict]:  # type: ignore[type-arg]
    return [
        make_rule("DAILY_REMINDER_1", 1, time="09:05"),
        make_rule("MANAGER_ESCALATION", 3, enabled=False, time="09:30", policy="manager"),
    ]


async def test_admin_lists_all_rules_including_disabled() -> None:
    service, *_ = build_service(rules=rules_fixture())
    rules = await service.list_rules(make_user(Role.ADMIN))
    assert [rule.code for rule in rules] == ["DAILY_REMINDER_1", "MANAGER_ESCALATION"]
    assert rules[1].enabled is False


async def test_update_rule_changes_only_enabled_and_time_and_audits() -> None:
    service, _, rules, audit = build_service(rules=rules_fixture())
    admin = make_user(Role.ADMIN)

    out = await service.update_rule(admin, "DAILY_REMINDER_1", RuleUpdate(time="9:10", enabled=False))

    assert (out.time, out.enabled) == ("09:10", False)
    stored = rules.docs["DAILY_REMINDER_1"]
    assert stored["level"] == 1 and stored["recipient_policy"] == "employee" and stored["code"] == "DAILY_REMINDER_1"
    assert len(audit.records) == 1
    record = audit.records[0]
    assert record["action"] == audit_actions.NOTIFICATION_RULE_UPDATE
    assert record["resource_id"] == "DAILY_REMINDER_1"
    assert record["changes"] == {"enabled": {"from": True, "to": False}, "time": {"from": "09:05", "to": "09:10"}}


async def test_update_rule_with_same_values_writes_no_audit() -> None:
    service, _, _, audit = build_service(rules=rules_fixture())
    out = await service.update_rule(make_user(Role.ADMIN), "DAILY_REMINDER_1", RuleUpdate(time="09:05", enabled=True))
    assert out.time == "09:05" and audit.records == []


async def test_update_unknown_rule_is_404() -> None:
    service, *_ = build_service(rules=rules_fixture())
    await expect_error(service.update_rule(make_user(Role.ADMIN), "NOPE", RuleUpdate(enabled=True)), 404)
