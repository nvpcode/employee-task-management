"""Test lập kế hoạch nhắc theo các kịch bản bắt buộc của spec (TC01-TC07, TC13, TC16, TC17) bằng bản giả trong bộ nhớ."""

from app.features.leaves.schemas import DayPart
from app.features.notifications.tests.fakes import TUESDAY, World, make_employee, utc


async def test_tc02_unconfirmed_employee_gets_exactly_one_first_reminder() -> None:
    b = make_employee("EMP002")
    world = World([b])
    created = await world.planner.plan(utc(2, 5, 30))  # 09:05:30 giờ VN
    assert len(created) == 1
    assert world.keys() == [f"EMP002:{TUESDAY}:DAILY_REMINDER_1:1"]


async def test_tc01_employee_confirmed_before_deadline_gets_nothing() -> None:
    a = make_employee("EMP001")
    world = World([a])
    world.confirm(a, utc(1, 45))  # 08:45 giờ VN
    assert await world.planner.plan(utc(2, 5)) == []


async def test_nothing_is_created_before_the_reminder_time() -> None:
    world = World([make_employee("EMP002")])
    assert await world.planner.plan(utc(2, 4, 59)) == []


async def test_tc07_running_the_planner_twice_does_not_duplicate() -> None:
    world = World([make_employee("EMP002")])
    first = await world.planner.plan(utc(2, 5))
    second = await world.planner.plan(utc(2, 5, 40))  # Beat chạy lặp trong cùng cửa sổ
    assert len(first) == 1 and second == []
    assert len(world.logs.docs) == 1


async def test_tc03_confirming_after_first_reminder_skips_second() -> None:
    b = make_employee("EMP002")
    world = World([b])
    await world.planner.plan(utc(2, 5))
    world.confirm(b, utc(2, 10))  # 09:10: xác nhận trễ
    await world.planner.plan(utc(2, 30))
    assert world.keys() == [f"EMP002:{TUESDAY}:DAILY_REMINDER_1:1"]  # không có nhắc lần 2


async def test_tc04_still_unconfirmed_at_second_reminder_gets_level_two() -> None:
    world = World([make_employee("EMP003")])
    await world.planner.plan(utc(2, 5))
    await world.planner.plan(utc(2, 30))
    assert world.keys() == [
        f"EMP003:{TUESDAY}:DAILY_REMINDER_1:1",
        f"EMP003:{TUESDAY}:DAILY_REMINDER_2:2",
    ]


async def test_second_reminder_can_be_disabled() -> None:
    world = World([make_employee("EMP003")], DAILY_REMINDER_2=False)
    await world.planner.plan(utc(2, 5))
    await world.planner.plan(utc(2, 30))
    assert world.keys() == [f"EMP003:{TUESDAY}:DAILY_REMINDER_1:1"]


async def test_catch_up_after_outage_sends_only_the_highest_level_once() -> None:
    """Beat sống lại lúc 09:31 sau khi bỏ lỡ cả hai mốc: chỉ gửi nhắc lần 2, không dồn cả lần 1."""
    world = World([make_employee("EMP004")])
    await world.planner.plan(utc(2, 31))
    assert world.keys() == [f"EMP004:{TUESDAY}:DAILY_REMINDER_2:2"]


async def test_catch_up_window_closes() -> None:
    world = World([make_employee("EMP004")])
    assert await world.planner.plan(utc(3, 31)) == []  # quá 60 phút sau nhắc lần 2 (02:30Z)


async def test_tc05_employee_on_full_day_leave_is_not_reminded() -> None:
    d = make_employee("EMP005")
    world = World([d])
    world.leaves.approved.append((d["_id"], TUESDAY, DayPart.FULL))
    assert await world.planner.plan(utc(2, 5)) == []


async def test_tc16_morning_leave_is_exempt_but_tc17_afternoon_leave_is_not() -> None:
    e, f = make_employee("EMP006"), make_employee("EMP007")
    world = World([e, f])
    world.leaves.approved.append((e["_id"], TUESDAY, DayPart.MORNING))
    world.leaves.approved.append((f["_id"], TUESDAY, DayPart.AFTERNOON))
    await world.planner.plan(utc(2, 5))
    assert world.keys() == [f"EMP007:{TUESDAY}:DAILY_REMINDER_1:1"]


async def test_tc06_inactive_employee_is_not_reminded() -> None:
    world = World([make_employee("EMP008", status="inactive")])
    assert await world.planner.plan(utc(2, 5)) == []


async def test_tc13_non_working_day_sends_nothing() -> None:
    world = World([make_employee("EMP009")])
    assert await world.planner.plan(utc(2, 5, day=21)) == []  # thứ Bảy 21/11


async def test_company_holiday_sends_nothing() -> None:
    world = World([make_employee("EMP010")])
    world.holidays.dates.add(TUESDAY)
    assert await world.planner.plan(utc(2, 5)) == []


async def test_escalation_is_off_by_default() -> None:
    manager = make_employee("MGR01")
    world = World([manager, make_employee("EMP011", manager_id=manager["_id"])])
    await world.planner.plan(utc(3, 0))
    assert all("ESCALATION" not in key for key in world.keys())


async def test_escalation_sends_one_digest_per_manager() -> None:
    manager = make_employee("MGR01")
    one = make_employee("EMP011", manager_id=manager["_id"])
    two = make_employee("EMP012", manager_id=manager["_id"])
    confirmed = make_employee("EMP013", manager_id=manager["_id"])
    world = World([manager, one, two, confirmed], MANAGER_ESCALATION=True)
    world.confirm(confirmed, utc(1, 50))
    world.confirm(manager, utc(1, 40))
    await world.planner.plan(utc(3, 0))  # 10:00 giờ VN
    digests = [doc for doc in world.logs.docs.values() if doc["rule_code"] == "MANAGER_ESCALATION"]
    assert len(digests) == 1
    assert digests[0]["recipient_id"] == manager["_id"]
    assert set(digests[0]["employee_ids"]) == {one["_id"], two["_id"]}  # người đã xác nhận không có trong thư


async def test_escalation_skips_employee_without_manager() -> None:
    world = World([make_employee("EMP014")], MANAGER_ESCALATION=True)
    await world.planner.plan(utc(3, 0))
    assert all("ESCALATION" not in key for key in world.keys())
