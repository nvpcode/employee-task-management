"""Ghi lịch sử đăng nhập vào collection `login_logs` (docs/spec.md §3.1, §7.1)."""

from bson import ObjectId
from pymongo.asynchronous.collection import AsyncCollection
from pymongo.asynchronous.database import AsyncDatabase

from app.core.time import utcnow
from app.db import collections


class LoginLogRepository:
    """Ghi mỗi lần thử đăng nhập (thành công hoặc thất bại) để truy vết và phát hiện tấn công dò mật khẩu."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col: AsyncCollection = db[collections.LOGIN_LOGS]

    async def record(
        self,
        *,
        user_id: ObjectId | None,
        email: str,
        success: bool,
        reason: str,
        ip: str | None,
        user_agent: str | None,
    ) -> None:
        """Ghi một lần thử đăng nhập. `user_id` là None khi email không tồn tại; `reason` là mã lý do ngắn."""
        await self._col.insert_one(
            {
                "user_id": user_id,
                "email": email,
                "success": success,
                "reason": reason,  # ok | unknown_email | inactive | bad_password | locked
                "ip": ip,
                "user_agent": user_agent,
                "logged_in_at": utcnow(),
            }
        )
