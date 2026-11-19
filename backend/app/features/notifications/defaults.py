"""Bộ quy tắc nhắc mặc định dựng từ cấu hình môi trường (docs/spec.md §13.2). Dùng bởi script seed."""

from typing import Any

from app.core.config import Settings
from app.features.notifications.schemas import TRIGGER_CLOCK, RecipientPolicy, RuleCode


def default_rules(settings: Settings) -> list[dict[str, Any]]:
    """Ba quy tắc: nhắc lần 1, nhắc lần 2 và báo quản lý (mặc định tắt). Chưa có `_id` và dấu thời gian."""
    return [
        {
            "code": RuleCode.DAILY_REMINDER_1.value,
            "enabled": True,
            "time": settings.reminder_1_time,
            "trigger_basis": TRIGGER_CLOCK,
            "level": 1,
            "recipient_policy": RecipientPolicy.EMPLOYEE.value,
        },
        {
            "code": RuleCode.DAILY_REMINDER_2.value,
            "enabled": settings.reminder_2_enabled,
            "time": settings.reminder_2_time,
            "trigger_basis": TRIGGER_CLOCK,
            "level": 2,
            "recipient_policy": RecipientPolicy.EMPLOYEE.value,
        },
        {
            "code": RuleCode.MANAGER_ESCALATION.value,
            "enabled": settings.escalation_enabled,
            "time": settings.escalation_time,
            "trigger_basis": TRIGGER_CLOCK,
            "level": 3,
            "recipient_policy": RecipientPolicy.MANAGER.value,
        },
    ]
