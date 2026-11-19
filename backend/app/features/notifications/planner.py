"""Lập kế hoạch nhắc: mỗi phút xem quy tắc nào đến giờ, ai chưa xác nhận, rồi tạo thông báo chống trùng (docs/spec.md §9.2 bước 1-5).

Chỉ TẠO thông báo ở trạng thái `pending`; việc gửi do worker làm sau (xem `sender.py`). Hàm `plan` idempotent: gọi lại nhiều
lần trong cùng cửa sổ chạy bù không tạo trùng nhờ unique index `idempotency_key`.

Vì sao mỗi phút một lần thay vì một cron cố định cho mỗi quy tắc: giờ nhắc nằm trong DB (Admin đổi được) và mỗi nhân viên có
thể có lịch/múi giờ riêng, nên "đến giờ chưa" phải tính lúc chạy. Phần lớn các phút không có ai đến giờ nên chi phí chỉ là vài truy vấn.
"""

from collections import defaultdict
from datetime import date, datetime
from typing import Any

from bson import ObjectId

from app.core.business_time import to_business_date
from app.core.config import Settings
from app.features.checkins.schemas import CheckinStatus
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.notifications.logs_repository import NotificationLogRepository
from app.features.notifications.rules_repository import NotificationRuleRepository
from app.features.notifications.schemas import CHANNEL_EMAIL, LogStatus, RecipientPolicy
from app.features.notifications.timing import build_idempotency_key, is_within_window, rule_due_at
from app.features.schedules.effective import EffectiveSchedule, ScheduleResolver

# (nhân viên, ngày nghiệp vụ `YYYY-MM-DD`) cần được nhắc theo một quy tắc.
Due = tuple[dict[str, Any], str]


class ReminderPlanner:
    def __init__(
        self,
        rules: NotificationRuleRepository,
        logs: NotificationLogRepository,
        employees: EmployeeRepository,
        schedules: ScheduleResolver,
        status: StatusResolver,
        settings: Settings,
    ) -> None:
        self._rules = rules
        self._logs = logs
        self._employees = employees
        self._schedules = schedules
        self._status = status
        self._settings = settings

    async def plan(self, now: datetime) -> list[ObjectId]:
        """Tạo thông báo cho mọi quy tắc đang đến giờ; trả `_id` các thông báo MỚI tạo để đưa vào hàng đợi."""
        rules = await self._rules.list_enabled()
        if not rules:
            return []
        employees = await self._employees.find_many({"status": EmploymentStatus.ACTIVE.value})
        if not employees:
            return []
        schedules = await self._schedules.for_employees(employees)

        created: list[ObjectId] = []
        # Quy tắc nhắc nhân viên xử lý từ mức CAO xuống THẤP, và một người đã thuộc quy tắc mức cao thì không nhận quy tắc mức thấp.
        # Vì sao: nếu Beat bị gián đoạn qua cả hai mốc, lần chạy bù chỉ gửi MỘT thư (mức cao nhất) thay vì dồn nhắc lần 1 và lần 2.
        covered: set[tuple[ObjectId, str]] = set()
        employee_rules = [rule for rule in rules if rule["recipient_policy"] == RecipientPolicy.EMPLOYEE.value]
        for rule in sorted(employee_rules, key=lambda item: item["level"], reverse=True):
            due = [
                entry
                for entry in self._due_employees(rule, employees, schedules, now)
                if (entry[0]["_id"], entry[1]) not in covered
            ]
            if not due:
                continue
            covered.update((employee["_id"], iso_date) for employee, iso_date in due)
            created += await self._plan_for_employees(rule, await self._still_unconfirmed(due, schedules, now), now)

        for rule in rules:
            if rule["recipient_policy"] != RecipientPolicy.MANAGER.value:
                continue
            due = self._due_employees(rule, employees, schedules, now)
            if due:
                created += await self._plan_for_managers(rule, await self._still_unconfirmed(due, schedules, now), now)
        return created

    def _due_employees(
        self,
        rule: dict[str, Any],
        employees: list[dict[str, Any]],
        schedules: dict[ObjectId, EffectiveSchedule],
        now: datetime,
    ) -> list[Due]:
        """Nhân viên mà quy tắc đang trong cửa sổ nhắc, tính theo múi giờ lịch của chính họ (đã gồm chạy bù)."""
        due: list[Due] = []
        for employee in employees:
            schedule = schedules[employee["_id"]]
            business_date = to_business_date(now, schedule.timezone)
            due_at = rule_due_at(business_date, rule["time"], schedule.timezone)
            if is_within_window(now, due_at, self._settings.notification_catchup_minutes):
                due.append((employee, business_date.isoformat()))
        return due

    async def _still_unconfirmed(
        self, due: list[Due], schedules: dict[ObjectId, EffectiveSchedule], now: datetime
    ) -> list[Due]:
        """Giữ lại người VẪN chưa xác nhận và đã quá hạn. Dùng đúng hàm suy ra trạng thái của màn "Hôm nay" nên không bao giờ lệch.

        Loại người đã xác nhận (TC01/TC03), được miễn trừ: nghỉ phép, ngày lễ, ngày không làm việc, tài khoản ngừng (TC05/06/13/16).
        Yêu cầu quá hạn để không nhắc trước hạn của chính người đó (lịch riêng có thể có hạn muộn hơn giờ nhắc).
        """
        by_date: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for employee, iso_date in due:
            by_date[iso_date].append(employee)

        kept: list[Due] = []
        for iso_date, people in by_date.items():
            resolved = await self._status.resolve_many(people, date.fromisoformat(iso_date), now, schedules)
            for person in people:
                resolution = resolved[person["_id"]].resolution
                if resolution.status == CheckinStatus.NOT_CHECKED_IN and resolution.is_overdue:
                    kept.append((person, iso_date))
        return kept

    async def _plan_for_employees(self, rule: dict[str, Any], people: list[Due], now: datetime) -> list[ObjectId]:
        created: list[ObjectId] = []
        for employee, iso_date in people:
            key = build_idempotency_key(employee["employee_code"], iso_date, rule["code"], rule["level"])
            log_id = await self._logs.insert_if_absent(
                self._document(rule, key, iso_date, now, recipient=employee, members=[employee])
            )
            if log_id is not None:
                created.append(log_id)
        return created

    async def _plan_for_managers(self, rule: dict[str, Any], people: list[Due], now: datetime) -> list[ObjectId]:
        """Một thư tổng hợp cho mỗi (quản lý, ngày). Nhân viên không có quản lý trực tiếp thì bỏ qua (MVP chỉ báo một cấp)."""
        groups: dict[tuple[ObjectId, str], list[dict[str, Any]]] = defaultdict(list)
        for employee, iso_date in people:
            if employee.get("manager_id") is not None:
                groups[(employee["manager_id"], iso_date)].append(employee)
        if not groups:
            return []

        managers = {doc["_id"]: doc for doc in await self._employees.get_many({manager_id for manager_id, _ in groups})}
        created: list[ObjectId] = []
        for (manager_id, iso_date), members in groups.items():
            manager = managers.get(manager_id)
            if manager is None or manager["status"] != EmploymentStatus.ACTIVE.value:
                continue
            key = build_idempotency_key(f"MGR-{manager['employee_code']}", iso_date, rule["code"], rule["level"])
            log_id = await self._logs.insert_if_absent(
                self._document(rule, key, iso_date, now, recipient=manager, members=members)
            )
            if log_id is not None:
                created.append(log_id)
        return created

    @staticmethod
    def _document(
        rule: dict[str, Any],
        key: str,
        iso_date: str,
        now: datetime,
        *,
        recipient: dict[str, Any],
        members: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Document `notification_logs` mới (docs/spec.md §7.3). `employee_ids` là những người được nhắc tới trong thư."""
        return {
            "idempotency_key": key,
            "rule_id": rule["_id"],
            "rule_code": rule["code"],
            "level": rule["level"],
            "channel": CHANNEL_EMAIL,
            "recipient_id": recipient["_id"],
            "recipient_email": recipient["email"],
            "employee_ids": [member["_id"] for member in members],
            "business_date": iso_date,
            "status": LogStatus.PENDING.value,
            "attempts": 0,
            "sent_at": None,
            "provider_message_id": None,
            "last_error": None,
            "next_retry_at": None,
            "locked_at": None,
            "created_at": now,
            "updated_at": now,
        }
