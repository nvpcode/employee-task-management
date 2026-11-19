"""Gửi một thông báo đã được lập kế hoạch (docs/spec.md §9.2 bước 6-7, §4.2).

Trình tự: nhận thông báo nguyên tử → KIỂM TRA LẠI điều kiện (có thể nhân viên vừa xác nhận, TC08) → dựng email → gửi →
ghi kết quả. Lỗi tạm thời được báo lại cho nơi gọi kèm số giây chờ để đặt lịch thử lại (có giới hạn, TC09).

Gửi đúng-một-lần là "cố gắng hết mức": nếu worker chết ĐÚNG giữa lúc SMTP đã nhận thư và lúc ghi `sent`, lần thử lại có thể gửi
thêm một thư. Đổi lại không bao giờ mất thông báo; khoảng hở này rất hẹp và hậu quả chỉ là một email nhắc thừa.
"""

import asyncio
import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from enum import StrEnum
from typing import Any

from bson import ObjectId

from app.core.business_time import get_zone
from app.core.config import Settings
from app.features.checkins.schemas import CheckinStatus
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.features.notifications.logs_repository import NotificationLogRepository
from app.features.notifications.mailer import OutgoingEmail, PermanentEmailError, TransientEmailError
from app.features.notifications.schemas import RuleCode
from app.features.notifications.templates import Member, RenderedEmail, render_employee_reminder, render_manager_digest
from app.features.notifications.timing import can_retry, retry_delay_seconds

logger = logging.getLogger(__name__)

STALE_LOCK = timedelta(minutes=5)  # khóa `sending` cũ hơn mức này coi như worker đã chết, cho phép nhận lại

Mailer = Callable[[OutgoingEmail], str]  # trả Message-ID; ném TransientEmailError/PermanentEmailError


class Outcome(StrEnum):
    SENT = "sent"
    CANCELLED = "cancelled"
    FAILED = "failed"
    RETRY = "retry"
    SKIPPED = "skipped"  # không nhận được (đã xử lý xong hoặc worker khác đang xử lý)


@dataclass(frozen=True)
class DeliveryResult:
    outcome: Outcome
    retry_in_seconds: int | None = None  # chỉ có khi `outcome == RETRY`


class NotificationSender:
    def __init__(
        self,
        logs: NotificationLogRepository,
        employees: EmployeeRepository,
        status: StatusResolver,
        mailer: Mailer,
        settings: Settings,
    ) -> None:
        self._logs = logs
        self._employees = employees
        self._status = status
        self._mailer = mailer
        self._settings = settings

    async def deliver(self, log_id: ObjectId, now: datetime) -> DeliveryResult:
        log = await self._logs.claim(log_id, now, STALE_LOCK)
        if log is None:
            return DeliveryResult(Outcome.SKIPPED)

        recipient = await self._employees.get_by_id(log["recipient_id"])
        if recipient is None or recipient["status"] != EmploymentStatus.ACTIVE.value:
            return await self._cancel(log, now, "Người nhận không còn hoạt động.")

        remaining = await self._members_still_unconfirmed(log, now)
        if not remaining:
            return await self._cancel(log, now, "Đã xác nhận hoặc được miễn trừ trước khi gửi.")

        email = self._build_email(log, recipient, remaining)
        try:
            # smtplib chặn luồng; chạy trong luồng riêng để không treo vòng lặp sự kiện.
            message_id = await asyncio.to_thread(self._mailer, email)
        except PermanentEmailError as exc:
            return await self._fail(log, now, str(exc))
        except TransientEmailError as exc:
            return await self._retry_or_fail(log, now, str(exc))

        await self._logs.mark_sent(log["_id"], now, email.to, message_id)
        logger.info("Đã gửi thông báo %s (lần thử %s)", log["idempotency_key"], log["attempts"])
        return DeliveryResult(Outcome.SENT)

    # --- Hàm phụ ---

    async def _members_still_unconfirmed(self, log: dict[str, Any], now: datetime) -> list[tuple[dict[str, Any], str]]:
        """Những người được nhắc tới trong thư mà đến lúc gửi VẪN chưa xác nhận; kèm giờ hạn hiển thị (`HH:MM`)."""
        members = await self._employees.get_many(log["employee_ids"])
        resolved = await self._status.resolve_many(members, date.fromisoformat(log["business_date"]), now)
        remaining: list[tuple[dict[str, Any], str]] = []
        for member in members:
            entry = resolved[member["_id"]]
            if entry.resolution.status == CheckinStatus.NOT_CHECKED_IN:
                local_deadline = entry.deadline_at.astimezone(get_zone(entry.schedule.timezone))
                remaining.append((member, local_deadline.strftime("%H:%M")))
        return remaining

    def _build_email(
        self, log: dict[str, Any], recipient: dict[str, Any], remaining: list[tuple[dict[str, Any], str]]
    ) -> OutgoingEmail:
        link = self._settings.frontend_base_url.rstrip("/") + "/"
        rendered: RenderedEmail
        if self._is_digest(log):
            members = [Member(person["employee_code"], person["full_name"]) for person, _ in remaining]
            rendered = render_manager_digest(recipient["full_name"], log["business_date"], members, link)
        else:
            person, deadline_text = remaining[0]
            rendered = render_employee_reminder(
                person["full_name"], log["business_date"], deadline_text, log["level"], link
            )
        return OutgoingEmail(recipient["email"], rendered.subject, rendered.text, rendered.html)

    @staticmethod
    def _is_digest(log: dict[str, Any]) -> bool:
        return log["rule_code"] == RuleCode.MANAGER_ESCALATION.value

    async def _cancel(self, log: dict[str, Any], now: datetime, reason: str) -> DeliveryResult:
        await self._logs.mark_cancelled(log["_id"], now, reason)
        logger.info("Hủy thông báo %s: %s", log["idempotency_key"], reason)
        return DeliveryResult(Outcome.CANCELLED)

    async def _fail(self, log: dict[str, Any], now: datetime, error: str) -> DeliveryResult:
        await self._logs.mark_failed(log["_id"], now, error)
        # Cảnh báo cho Admin qua log mức ERROR (giao diện xem nhật ký email sẽ có ở Phase 4).
        logger.error("Gửi thông báo %s thất bại: %s", log["idempotency_key"], error)
        return DeliveryResult(Outcome.FAILED)

    async def _retry_or_fail(self, log: dict[str, Any], now: datetime, error: str) -> DeliveryResult:
        attempts = int(log["attempts"])
        if not can_retry(attempts, self._settings.notification_max_attempts):
            return await self._fail(log, now, f"Hết số lần thử ({attempts}): {error}")
        delay = retry_delay_seconds(attempts, self._settings.notification_retry_base_seconds)
        await self._logs.mark_retrying(log["_id"], now, error, now + timedelta(seconds=delay))
        logger.warning("Thông báo %s lỗi tạm thời, thử lại sau %ss: %s", log["idempotency_key"], delay, error)
        return DeliveryResult(Outcome.RETRY, delay)
