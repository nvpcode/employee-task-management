"""Chuyển đổi giữa chuỗi id (API) và `ObjectId` (MongoDB)."""

from bson import ObjectId
from bson.errors import InvalidId

from app.core.errors import not_found


def parse_object_id(value: str, what: str = "Dữ liệu") -> ObjectId:
    """Đổi id từ đường dẫn URL sang ObjectId; id sai định dạng coi như không tồn tại (404)."""
    try:
        return ObjectId(value)
    except (InvalidId, TypeError) as exc:
        raise not_found(what) from exc


def to_object_id(value: str | None) -> ObjectId | None:
    """Đổi id đã được schema kiểm tra (`ObjectIdStr`) sang ObjectId; None giữ nguyên None."""
    return ObjectId(value) if value else None


def to_str_id(value: ObjectId | None) -> str | None:
    """Đổi ObjectId sang chuỗi để trả ra API; None giữ nguyên None."""
    return str(value) if value is not None else None
