"""So sánh giá trị cũ/mới của các trường được đổi để ghi vào audit log."""

from typing import Any

from bson import ObjectId


def diff_changes(before: dict[str, Any], fields: dict[str, Any]) -> dict[str, Any]:
    """Trả về `{field: {"from": giá trị cũ, "to": giá trị mới}}` cho các trường trong `fields`.

    ObjectId được đổi sang chuỗi để lưu audit dạng JSON-thân thiện; không dùng cho trường nhạy cảm (mật khẩu).
    """

    def plain(value: Any) -> Any:
        return str(value) if isinstance(value, ObjectId) else value

    return {key: {"from": plain(before.get(key)), "to": plain(value)} for key, value in fields.items()}
