"""Bản giả trong bộ nhớ của các repository để kiểm thử planner/sender mà không cần MongoDB.

Cố ý dùng `StatusResolver` và `resolve_status` THẬT (chỉ thay lớp truy cập dữ liệu) để test phản ánh đúng hành vi suy ra trạng thái.
"""

from datetime import datetime, time, timedelta, timezone
from typing import Any

from bson import ObjectId

from app.core.config import Settings
from app.features.checkins.status_resolver import StatusResolver
from app.features.leaves.schemas import DayPart
from app.features.notifications.defaults import default_rules
from app.features.notifications.planner import ReminderPlanner
from app.features.notifications.schemas import LogStatus
from app.features.notifications.sender import NotificationSender
from app.features.schedules.effective import EffectiveSchedule

TZ = "Asia/Ho_Chi_Minh"
TUESDAY = "2026-11-17"  # ngày làm việc; hạn 09:00 = 02:00Z, nhắc 1 = 02:05Z, nhắc 2 = 02:30Z, báo quản lý = 03:00Z


def utc(hour: int, minute: int = 0, second: int = 0, day: int = 17) -> datetime:
    return datetime(2026, 11, day, hour, minute, second, tzinfo=timezone.utc)


def make_settings(**overrides: Any) -> Settings:
    return Settings(_env_file=None, jwt_secret="x" * 32, smtp_host="smtp.test", smtp_from="no-reply@test.example", **overrides)


def make_employee(code: str, *, status: str = "active", manager_id: ObjectId | None = None, name: str | None = None) -> dict[str, Any]:
    return {
        "_id": ObjectId(),
        "employee_code": code,
        "full_name": name or f"Nhân viên {code}",
        "email": f"{code.lower()}@example.com",
        "status": status,
        "manager_id": manager_id,
        "schedule_id": None,
    }


def make_schedule(weekdays: frozenset[int] = frozenset({1, 2, 3, 4, 5})) -> EffectiveSchedule:
    return EffectiveSchedule(timezone=TZ, weekdays=weekdays, deadline=time(9, 0), schedule_id=None)


class FakeRules:
    def __init__(self, settings: Settings, **overrides: bool) -> None:
        rules = default_rules(settings)
        self.rules = [{**rule, "_id": ObjectId(), **{"enabled": overrides.get(rule["code"], rule["enabled"])}} for rule in rules]

    async def list_enabled(self) -> list[dict[str, Any]]:
        return sorted((rule for rule in self.rules if rule["enabled"]), key=lambda rule: rule["level"])


class FakeEmployees:
    def __init__(self, people: list[dict[str, Any]]) -> None:
        self.people = {person["_id"]: person for person in people}

    async def find_many(self, query: dict[str, Any], limit: int = 2000) -> list[dict[str, Any]]:
        wanted = query.get("status")
        return [person for person in self.people.values() if wanted is None or person["status"] == wanted]

    async def get_many(self, ids: Any) -> list[dict[str, Any]]:
        return [self.people[item] for item in ids if item in self.people]

    async def get_by_id(self, employee_id: ObjectId) -> dict[str, Any] | None:
        return self.people.get(employee_id)


class FakeSchedules:
    def __init__(self, schedule: EffectiveSchedule) -> None:
        self.schedule = schedule

    async def for_employees(self, employees: Any) -> dict[ObjectId, EffectiveSchedule]:
        return {person["_id"]: self.schedule for person in employees}

    async def default_schedule(self) -> EffectiveSchedule:
        return self.schedule


class FakeCheckins:
    def __init__(self) -> None:
        self.confirmed: dict[tuple[ObjectId, str], datetime] = {}

    async def find_on(self, employee_ids: Any, iso_date: str) -> list[dict[str, Any]]:
        return [
            {"employee_id": item, "confirmed_at": self.confirmed[(item, iso_date)]}
            for item in employee_ids
            if (item, iso_date) in self.confirmed
        ]


class FakeLeaves:
    def __init__(self) -> None:
        self.approved: list[tuple[ObjectId, str, DayPart]] = []  # (nhân viên, ngày, phần ngày)

    async def find_approved_covering(self, employee_ids: Any, iso_date: str) -> list[dict[str, Any]]:
        ids = set(employee_ids)
        return [{"employee_id": who, "day_part": part.value} for who, day, part in self.approved if who in ids and day == iso_date]


class FakeHolidays:
    def __init__(self) -> None:
        self.dates: set[str] = set()

    async def is_holiday(self, iso_date: str) -> bool:
        return iso_date in self.dates


class FakeLogs:
    """Mô phỏng ngữ nghĩa của `NotificationLogRepository`, gồm khóa chống trùng và `claim` nguyên tử."""

    def __init__(self) -> None:
        self.docs: dict[ObjectId, dict[str, Any]] = {}

    async def insert_if_absent(self, document: dict[str, Any]) -> ObjectId | None:
        if any(doc["idempotency_key"] == document["idempotency_key"] for doc in self.docs.values()):
            return None
        log_id = ObjectId()
        self.docs[log_id] = {**document, "_id": log_id}
        return log_id

    async def get(self, log_id: ObjectId) -> dict[str, Any] | None:
        return self.docs.get(log_id)

    async def claim(self, log_id: ObjectId, now: datetime, stale_after: timedelta) -> dict[str, Any] | None:
        doc = self.docs.get(log_id)
        if doc is None:
            return None
        claimable = doc["status"] in (LogStatus.PENDING.value, LogStatus.RETRYING.value) or (
            doc["status"] == LogStatus.SENDING.value and doc["locked_at"] < now - stale_after
        )
        if not claimable:
            return None
        doc.update(status=LogStatus.SENDING.value, locked_at=now, updated_at=now, attempts=doc["attempts"] + 1)
        return dict(doc)

    def _finish(self, log_id: ObjectId, now: datetime, **fields: Any) -> None:
        self.docs[log_id].update(fields, updated_at=now, locked_at=None)

    async def mark_sent(self, log_id: ObjectId, now: datetime, recipient_email: str, message_id: str) -> None:
        self._finish(log_id, now, status=LogStatus.SENT.value, sent_at=now, recipient_email=recipient_email, provider_message_id=message_id, last_error=None)

    async def mark_cancelled(self, log_id: ObjectId, now: datetime, reason: str) -> None:
        self._finish(log_id, now, status=LogStatus.CANCELLED.value, last_error=reason)

    async def mark_failed(self, log_id: ObjectId, now: datetime, error: str) -> None:
        self._finish(log_id, now, status=LogStatus.FAILED.value, last_error=error)

    async def mark_retrying(self, log_id: ObjectId, now: datetime, error: str, next_retry_at: datetime) -> None:
        self._finish(log_id, now, status=LogStatus.RETRYING.value, last_error=error, next_retry_at=next_retry_at)


class World:
    """Một "thế giới" thử nghiệm: dữ liệu giả + planner/sender thật nối vào đó."""

    def __init__(self, people: list[dict[str, Any]], *, weekdays: frozenset[int] = frozenset({1, 2, 3, 4, 5}), **rule_flags: bool) -> None:
        self.settings = make_settings()
        self.people = people
        self.checkins, self.leaves, self.holidays, self.logs = FakeCheckins(), FakeLeaves(), FakeHolidays(), FakeLogs()
        self.employees = FakeEmployees(people)
        schedules = FakeSchedules(make_schedule(weekdays))
        self.status = StatusResolver(self.checkins, self.leaves, self.holidays, schedules)  # type: ignore[arg-type]
        self.planner = ReminderPlanner(
            FakeRules(self.settings, **rule_flags), self.logs, self.employees, schedules, self.status, self.settings  # type: ignore[arg-type]
        )
        self.sent: list[Any] = []
        self.mailer_errors: list[BaseException] = []  # lỗi sẽ ném lần lượt ở mỗi lần gửi (rỗng = thành công)
        self.sender = NotificationSender(self.logs, self.employees, self.status, self._send, self.settings)  # type: ignore[arg-type]

    def _send(self, email: Any) -> str:
        if self.mailer_errors:
            raise self.mailer_errors.pop(0)
        self.sent.append(email)
        return f"<msg-{len(self.sent)}@test.example>"

    def confirm(self, person: dict[str, Any], at: datetime, iso_date: str = TUESDAY) -> None:
        self.checkins.confirmed[(person["_id"], iso_date)] = at

    def keys(self) -> list[str]:
        return sorted(doc["idempotency_key"] for doc in self.logs.docs.values())

    def status_of(self, key_part: str) -> str:
        return next(doc["status"] for doc in self.logs.docs.values() if key_part in doc["idempotency_key"])

