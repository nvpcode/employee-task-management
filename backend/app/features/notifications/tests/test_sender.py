"""Test gửi thông báo: kiểm tra lại điều kiện lúc gửi (TC08), retry có giới hạn (TC09), lỗi vĩnh viễn, không gửi hai lần."""

from datetime import datetime, timedelta

from bson import ObjectId

from app.features.leaves.schemas import DayPart
from app.features.notifications.mailer import PermanentEmailError, TransientEmailError
from app.features.notifications.sender import Outcome
from app.features.notifications.tests.fakes import TUESDAY, World, make_employee, utc


async def planned(world: World, at: datetime | None = None) -> ObjectId:
    """Lập thông báo và trả `_id` của thông báo đầu tiên."""
    ids = await world.planner.plan(at or utc(2, 5))
    assert len(ids) >= 1
    return ids[0]


async def test_happy_path_sends_and_records_message_id() -> None:
    world = World([make_employee("EMP002", name="Lan")])
    log_id = await planned(world)
    result = await world.sender.deliver(log_id, utc(2, 5, 10))
    assert result.outcome == Outcome.SENT
    assert len(world.sent) == 1 and world.sent[0].to == "emp002@example.com"
    assert "Lan" in world.sent[0].text and "trước 09:00" in world.sent[0].text
    doc = world.logs.docs[log_id]
    assert doc["status"] == "sent" and doc["attempts"] == 1 and doc["provider_message_id"].startswith("<msg-")


async def test_tc08_employee_confirms_between_plan_and_send_cancels_the_email() -> None:
    b = make_employee("EMP002")
    world = World([b])
    log_id = await planned(world)
    world.confirm(b, utc(2, 6))  # xác nhận ngay sau khi thông báo được lập, trước khi worker gửi
    result = await world.sender.deliver(log_id, utc(2, 7))
    assert result.outcome == Outcome.CANCELLED
    assert world.sent == []
    assert world.logs.docs[log_id]["status"] == "cancelled"


async def test_leave_approved_before_send_cancels_the_email() -> None:
    b = make_employee("EMP002")
    world = World([b])
    log_id = await planned(world)
    world.leaves.approved.append((b["_id"], TUESDAY, DayPart.FULL))
    assert (await world.sender.deliver(log_id, utc(2, 7))).outcome == Outcome.CANCELLED
    assert world.sent == []


async def test_inactive_recipient_is_cancelled() -> None:
    b = make_employee("EMP002")
    world = World([b])
    log_id = await planned(world)
    b["status"] = "inactive"
    assert (await world.sender.deliver(log_id, utc(2, 7))).outcome == Outcome.CANCELLED
    assert world.sent == []


async def test_tc09_transient_errors_retry_with_backoff_then_fail_after_max_attempts() -> None:
    world = World([make_employee("EMP002")])
    log_id = await planned(world)
    world.mailer_errors = [TransientEmailError("timeout")] * 3

    first = await world.sender.deliver(log_id, utc(2, 6))
    assert (first.outcome, first.retry_in_seconds) == (Outcome.RETRY, 60)
    second = await world.sender.deliver(log_id, utc(2, 8))
    assert (second.outcome, second.retry_in_seconds) == (Outcome.RETRY, 300)
    third = await world.sender.deliver(log_id, utc(2, 15))
    assert third.outcome == Outcome.FAILED  # đã thử 3 lần: dừng, không thử vô hạn

    doc = world.logs.docs[log_id]
    assert doc["status"] == "failed" and doc["attempts"] == 3 and "timeout" in doc["last_error"]
    assert (await world.sender.deliver(log_id, utc(2, 20))).outcome == Outcome.SKIPPED  # trạng thái cuối: không nhận lại


async def test_retry_can_succeed_later_and_is_sent_exactly_once() -> None:
    world = World([make_employee("EMP002")])
    log_id = await planned(world)
    world.mailer_errors = [TransientEmailError("busy")]
    assert (await world.sender.deliver(log_id, utc(2, 6))).outcome == Outcome.RETRY
    assert (await world.sender.deliver(log_id, utc(2, 8))).outcome == Outcome.SENT
    assert len(world.sent) == 1
    assert world.logs.docs[log_id]["attempts"] == 2


async def test_permanent_error_fails_immediately_without_retry() -> None:
    world = World([make_employee("EMP002")])
    log_id = await planned(world)
    world.mailer_errors = [PermanentEmailError("535 bad credentials")]
    assert (await world.sender.deliver(log_id, utc(2, 6))).outcome == Outcome.FAILED
    assert world.logs.docs[log_id]["attempts"] == 1


async def test_delivering_the_same_notification_twice_sends_one_email() -> None:
    """Hàng đợi giao tin nhắn hai lần (acks_late, sweep): lần sau không nhận được thông báo đã gửi."""
    world = World([make_employee("EMP002")])
    log_id = await planned(world)
    assert (await world.sender.deliver(log_id, utc(2, 6))).outcome == Outcome.SENT
    assert (await world.sender.deliver(log_id, utc(2, 6, 1))).outcome == Outcome.SKIPPED
    assert len(world.sent) == 1


async def test_notification_being_sent_by_another_worker_is_skipped_until_lock_is_stale() -> None:
    world = World([make_employee("EMP002")])
    log_id = await planned(world)
    await world.logs.claim(log_id, utc(2, 6), timedelta(minutes=5))  # worker khác đang giữ
    assert (await world.sender.deliver(log_id, utc(2, 7))).outcome == Outcome.SKIPPED
    assert (await world.sender.deliver(log_id, utc(2, 12))).outcome == Outcome.SENT  # khóa cũ > 5 phút: worker kia coi như đã chết


async def test_manager_digest_lists_only_people_still_unconfirmed_at_send_time() -> None:
    manager = make_employee("MGR01", name="Quản Lý")
    one = make_employee("EMP011", manager_id=manager["_id"], name="Lan")
    two = make_employee("EMP012", manager_id=manager["_id"], name="Hùng")
    world = World([manager, one, two], MANAGER_ESCALATION=True)
    world.confirm(manager, utc(1, 40))
    await world.planner.plan(utc(3, 0))
    digest_id = next(i for i, d in world.logs.docs.items() if d["rule_code"] == "MANAGER_ESCALATION")
    world.confirm(two, utc(3, 0, 20))  # Hùng xác nhận ngay trước khi thư gửi đi
    assert (await world.sender.deliver(digest_id, utc(3, 1))).outcome == Outcome.SENT
    mail = world.sent[-1]
    assert mail.to == "mgr01@example.com"
    assert "Lan (EMP011)" in mail.text and "Hùng" not in mail.text
    assert "1 người trong nhóm" in mail.subject


async def test_digest_is_cancelled_when_everyone_confirmed() -> None:
    manager = make_employee("MGR01")
    one = make_employee("EMP011", manager_id=manager["_id"])
    world = World([manager, one], MANAGER_ESCALATION=True)
    world.confirm(manager, utc(1, 40))
    await world.planner.plan(utc(3, 0))
    digest_id = next(i for i, d in world.logs.docs.items() if d["rule_code"] == "MANAGER_ESCALATION")
    world.confirm(one, utc(3, 0, 30))
    assert (await world.sender.deliver(digest_id, utc(3, 1))).outcome == Outcome.CANCELLED

