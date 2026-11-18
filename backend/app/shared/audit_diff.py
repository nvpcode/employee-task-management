"""So sánh giá trị cũ/mới của các trường được đổi để ghi vào audit log."""

from typing import Any

from bson import ObjectId


def _plain(value: Any) -> Any:
    """Đổi ObjectId (kể cả trong danh sách) sang chuỗi để audit lưu dạng JSON-thân thiện."""
    if isinstance(value, ObjectId):
        return str(value)
    if isinstance(value, list):
        return [_plain(item) for item in value]
    return value


def diff_changes(before: dict[str, Any], fields: dict[str, Any]) -> dict[str, Any]:
    """Trả về `{field: {"from": giá trị cũ, "to": giá trị mới}}` cho các trường trong `fields`.

    Không dùng cho trường nhạy cảm (mật khẩu).
    """
    return {key: {"from": _plain(before.get(key)), "to": _plain(value)} for key, value in fields.items()}
