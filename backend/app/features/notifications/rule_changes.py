"""Nhãn hiển thị của quy tắc nhắc và tính phần thay đổi khi Admin sửa quy tắc. Hàm thuần, không I/O."""

from typing import Any

from app.features.notifications.admin_schemas import RuleUpdate
from app.features.notifications.schemas import RuleCode

# Nhãn và mô tả theo mã quy tắc. Đặt ở code (không lưu DB) vì mã là hằng của hệ thống và Admin không được đổi.
RULE_TEXT: dict[str, tuple[str, str]] = {
    RuleCode.DAILY_REMINDER_1.value: ("Nhắc lần 1", "Gửi email nhắc nhân viên chưa xác nhận kế hoạch."),
    RuleCode.DAILY_REMINDER_2.value: ("Nhắc lần 2", "Nhắc lại nhân viên vẫn chưa xác nhận sau lần 1."),
    RuleCode.MANAGER_ESCALATION.value: ("Báo quản lý", "Gửi quản lý trực tiếp một thư tổng hợp những người chưa xác nhận."),
}


def rule_label(code: str) -> str:
    """Nhãn tiếng Việt của quy tắc; mã lạ (chưa có nhãn) hiện đúng mã để không giấu thông tin."""
    return RULE_TEXT.get(code, (code, ""))[0]


def rule_description(code: str) -> str:
    return RULE_TEXT.get(code, (code, ""))[1]


def diff_rule(current: dict[str, Any], update: RuleUpdate) -> dict[str, dict[str, Any]]:
    """Các trường THỰC SỰ đổi, dạng `{field: {"from": ..., "to": ...}}` (cùng khuôn với audit log).

    Trường gửi lên nhưng bằng giá trị hiện tại bị bỏ qua: không ghi DB và không tạo bản ghi audit thừa.
    """
    changes: dict[str, dict[str, Any]] = {}
    if update.enabled is not None and update.enabled != current["enabled"]:
        changes["enabled"] = {"from": current["enabled"], "to": update.enabled}
    if update.time is not None and update.time != current["time"]:
        changes["time"] = {"from": current["time"], "to": update.time}
    return changes
