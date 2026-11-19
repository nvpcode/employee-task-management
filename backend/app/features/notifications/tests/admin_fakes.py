"""Bản giả trong bộ nhớ cho test quản trị thông báo (nhật ký, quy tắc, nhân viên, audit), không cần MongoDB.

Tách khỏi `fakes.py` (dùng cho planner/sender) để không đụng test cũ.
"""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.notifications.admin_service import NotificationAdminService
from app.features.notifications.schemas import LogStatus

NOW = datetime(2026, 11, 17, 3, 0, tzinfo=timezone.utc)


def make_user(role: Role, user_id: ObjectId | None = None) -> AuthUser:
    return AuthUser(
        id=str(user_id or ObjectId()),
        role=role,
        full_name=f"Người dùng {role.value}",
        email=f"{role.value.lower()}@example.com",
        department_id=None,
        must_change_password=False,
    )


def make_person(name: str, manager_id: ObjectId | None = None) -> dict[str, Any]:
    return {"_id": ObjectId(), "full_name": name, "manager_id": manager_id}


def make_log(
    recipient: dict[str, Any],
    members: list[dict[str, Any]] | None = None,
    *,
    status: str = LogStatus.SENT.value,
    last_error: str | None = None,
    attempts: int = 1,
) -> dict[str, Any]:
    return {
        "_id": ObjectId(),
        "idempotency_key": f"K:{ObjectId()}",
        "rule_code": "DAILY_REMINDER_1",
        "level": 1,
        "channel": "email",
        "recipient_id": recipient["_id"],
        "recipient_email": "nguoi.nhan@example.com",
        "employee_ids": [member["_id"] for member in (members if members is not None else [recipient])],
        "business_date": "2026-11-17",
        "status": status,
        "attempts": attempts,
        "sent_at": NOW if status == LogStatus.SENT.value else None,
        "provider_message_id": "<msg-1@test>" if status == LogStatus.SENT.value else None,
        "last_error": last_error,
        "next_retry_at": None,
        "locked_at": None,
        "created_at": NOW,
        "updated_at": NOW,
    }


class FakeAdminLogs:
    def __init__(self, docs: list[dict[str, Any]]) -> None:
        self.docs = {doc["_id"]: doc for doc in docs}
        self.last_query: dict[str, Any] | None = None

    async def get(self, log_id: ObjectId) -> dict[str, Any] | None:
        # Trả bản SAO như MongoDB thật (mỗi lần đọc là một document riêng); trả đối tượng gốc sẽ làm bản đã đọc bị cập nhật ngầm theo.
        doc = self.docs.get(log_id)
        return dict(doc) if doc is not None else None

    async def search(self, query: dict[str, Any], skip: int, limit: int) -> tuple[list[dict[str, Any]], int]:
        self.last_query = query
        items = list(self.docs.values())
        return items[skip : skip + limit], len(items)

    async def count_by_status(self, query: dict[str, Any]) -> dict[str, int]:
        self.last_query = query
        counts: dict[str, int] = {}
        for doc in self.docs.values():
            counts[doc["status"]] = counts.get(doc["status"], 0) + 1
        return counts

    async def reset_failed(self, log_id: ObjectId, now: datetime) -> dict[str, Any] | None:
        """Cùng ngữ nghĩa bản thật: chỉ đổi khi đang `failed`."""
        doc = self.docs.get(log_id)
        if doc is None or doc["status"] != LogStatus.FAILED.value:
            return None
        doc.update(status=LogStatus.PENDING.value, attempts=0, last_error=None, next_retry_at=None, locked_at=None, updated_at=now)
        return dict(doc)


class FakeAdminRules:
    def __init__(self, docs: list[dict[str, Any]]) -> None:
        self.docs = {doc["code"]: doc for doc in docs}

    async def list_all(self) -> list[dict[str, Any]]:
        return sorted(self.docs.values(), key=lambda doc: doc["level"])

    async def get_by_code(self, code: str) -> dict[str, Any] | None:
        return self.docs.get(code)

    async def update_fields(self, code: str, fields: dict[str, Any], now: datetime) -> dict[str, Any] | None:
        doc = self.docs.get(code)
        if doc is None:
            return None
        doc.update(fields, updated_at=now)
        return doc


class FakeDirectory:
    """Thay `EmployeeRepository` ở hai hàm service dùng: `get_many` và `find_ids_by_manager`."""

    def __init__(self, people: list[dict[str, Any]]) -> None:
        self.people = {person["_id"]: person for person in people}

    async def get_many(self, ids: Any) -> list[dict[str, Any]]:
        return [self.people[item] for item in ids if item in self.people]

    async def find_ids_by_manager(self, manager_id: ObjectId) -> list[ObjectId]:
        return [person["_id"] for person in self.people.values() if person.get("manager_id") == manager_id]


class FakeAudit:
    def __init__(self) -> None:
        self.records: list[dict[str, Any]] = []

    async def record(self, **kwargs: Any) -> None:
        self.records.append(kwargs)


def make_rule(code: str, level: int, *, enabled: bool = True, time: str = "09:05", policy: str = "employee") -> dict[str, Any]:
    return {"_id": ObjectId(), "code": code, "enabled": enabled, "time": time, "trigger_basis": "clock", "level": level, "recipient_policy": policy}


def build_service(
    logs: list[dict[str, Any]] | None = None,
    people: list[dict[str, Any]] | None = None,
    rules: list[dict[str, Any]] | None = None,
) -> tuple[NotificationAdminService, FakeAdminLogs, FakeAdminRules, FakeAudit]:
    fake_logs, fake_rules, audit = FakeAdminLogs(logs or []), FakeAdminRules(rules or []), FakeAudit()
    # Các bản giả khớp giao diện mà service dùng; kiểu bị nới có chủ ý vì chỉ test mới truyền bản giả vào.
    service = NotificationAdminService(fake_logs, fake_rules, FakeDirectory(people or []), audit)  # type: ignore[arg-type]
    return service, fake_logs, fake_rules, audit
