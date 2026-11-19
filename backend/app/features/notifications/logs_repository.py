"""Truy cập collection `notification_logs` (nhật ký gửi). Chỉ thao tác DB; các chuyển trạng thái đều nguyên tử."""

from datetime import datetime, timedelta
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, ReturnDocument
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.db import collections
from app.features.notifications.schemas import LogStatus

_SWEEP_LIMIT = 200


class NotificationLogRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.NOTIFICATION_LOGS]

    async def get(self, log_id: ObjectId) -> dict[str, Any] | None:
        return await self._col.find_one({"_id": log_id})

    async def insert_if_absent(self, document: dict[str, Any]) -> ObjectId | None:
        """Tạo thông báo mới; trả `_id`, hoặc None nếu khóa chống trùng đã tồn tại (Beat chạy lặp, TC07).

        Chốt chặn cuối cùng là unique index `idempotency_key`, nên an toàn cả khi hai tiến trình tạo cùng lúc.
        """
        try:
            result = await self._col.insert_one(document)
        except DuplicateKeyError:
            return None
        return result.inserted_id

    async def claim(self, log_id: ObjectId, now: datetime, stale_after: timedelta) -> dict[str, Any] | None:
        """Nhận thông báo để gửi: chuyển sang `sending` và tăng `attempts`, nguyên tử.

        Chỉ nhận được khi đang `pending`/`retrying`, hoặc `sending` nhưng khóa đã cũ quá `stale_after` (worker trước đó chết
        giữa chừng). Hai worker cùng nhận một thông báo thì chỉ một bên thành công.
        """
        return await self._col.find_one_and_update(
            {
                "_id": log_id,
                "$or": [
                    {"status": {"$in": [LogStatus.PENDING.value, LogStatus.RETRYING.value]}},
                    {"status": LogStatus.SENDING.value, "locked_at": {"$lt": now - stale_after}},
                ],
            },
            {"$set": {"status": LogStatus.SENDING.value, "locked_at": now, "updated_at": now}, "$inc": {"attempts": 1}},
            return_document=ReturnDocument.AFTER,
        )

    async def mark_sent(self, log_id: ObjectId, now: datetime, recipient_email: str, message_id: str) -> None:
        await self._finish(
            log_id,
            now,
            {"status": LogStatus.SENT.value, "sent_at": now, "recipient_email": recipient_email, "provider_message_id": message_id, "last_error": None},
        )

    async def mark_cancelled(self, log_id: ObjectId, now: datetime, reason: str) -> None:
        await self._finish(log_id, now, {"status": LogStatus.CANCELLED.value, "last_error": reason})

    async def mark_failed(self, log_id: ObjectId, now: datetime, error: str) -> None:
        await self._finish(log_id, now, {"status": LogStatus.FAILED.value, "last_error": error})

    async def mark_retrying(self, log_id: ObjectId, now: datetime, error: str, next_retry_at: datetime) -> None:
        await self._finish(
            log_id, now, {"status": LogStatus.RETRYING.value, "last_error": error, "next_retry_at": next_retry_at}
        )

    async def find_stuck(self, now: datetime, grace: timedelta, sending_grace: timedelta) -> list[ObjectId]:
        """Thông báo bị bỏ quên: đã tạo/đến hạn thử lại nhưng không ai gửi (Redis mất tin nhắn, worker chết, TC15).

        `grace` áp cho `pending`/`retrying`; `sending_grace` (nên bằng thời hạn khóa cũ của `claim`) áp cho `sending`.
        Beat gửi lại vào hàng đợi; việc `claim` nguyên tử đảm bảo gửi lại không gây gửi trùng.
        """
        cutoff = now - grace
        query = {
            "$or": [
                {"status": LogStatus.PENDING.value, "created_at": {"$lt": cutoff}},
                {"status": LogStatus.RETRYING.value, "next_retry_at": {"$lt": cutoff}},
                {"status": LogStatus.SENDING.value, "locked_at": {"$lt": now - sending_grace}},
            ]
        }
        docs = await self._col.find(query, {"_id": 1}).sort("created_at", ASCENDING).to_list(length=_SWEEP_LIMIT)
        return [doc["_id"] for doc in docs]

    async def _finish(self, log_id: ObjectId, now: datetime, fields: dict[str, Any]) -> None:
        await self._col.update_one({"_id": log_id}, {"$set": {**fields, "updated_at": now, "locked_at": None}})
