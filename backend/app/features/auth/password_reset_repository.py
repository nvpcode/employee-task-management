"""Truy cập collection `password_resets`. Không có logic nghiệp vụ; chỉ lưu băm token, không bao giờ lưu token thô."""

from datetime import datetime
from typing import Any

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.db import collections


class PasswordResetRepository:
    """Lưu và tiêu thụ token đặt lại mật khẩu."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.PASSWORD_RESETS]

    async def insert(
        self, *, token_hash: str, employee_id: ObjectId, created_at: datetime, expires_at: datetime
    ) -> None:
        """Lưu một token mới (chỉ băm); `used_at` là None cho tới khi dùng hoặc bị vô hiệu hóa."""
        await self._col.insert_one(
            {
                "token_hash": token_hash,
                "employee_id": employee_id,
                "created_at": created_at,
                "expires_at": expires_at,
                "used_at": None,
            }
        )

    async def invalidate_pending(self, employee_id: ObjectId, now: datetime) -> None:
        """Vô hiệu hóa mọi token chưa dùng của người này (đánh dấu `used_at`), để chỉ liên kết mới nhất còn hiệu lực."""
        await self._col.update_many(
            {"employee_id": employee_id, "used_at": None},
            {"$set": {"used_at": now}},
        )

    async def find_usable(self, token_hash: str, now: datetime) -> dict[str, Any] | None:
        """Tìm token còn dùng được (đúng băm, chưa dùng, còn hạn) mà KHÔNG đánh dấu đã dùng.

        Cùng điều kiện với `consume` để "kiểm tra trước" và "tiêu thụ" luôn cho cùng kết quả tại cùng thời điểm.
        """
        return await self._col.find_one({"token_hash": token_hash, "used_at": None, "expires_at": {"$gt": now}})

    async def consume(self, token_hash: str, now: datetime) -> dict[str, Any] | None:
        """Tiêu thụ token NGUYÊN TỬ: một `find_one_and_update` có điều kiện (đúng băm, chưa dùng, còn hạn).

        Hai request song song cùng token thì chỉ một request khớp điều kiện và nhận document; request còn lại nhận None.
        Trả None khi token sai, hết hạn hoặc đã dùng (cố ý không phân biệt).
        """
        return await self._col.find_one_and_update(
            {"token_hash": token_hash, "used_at": None, "expires_at": {"$gt": now}},
            {"$set": {"used_at": now}},
            return_document=ReturnDocument.AFTER,
        )
