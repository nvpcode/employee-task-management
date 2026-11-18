"""Ghi nhật ký thao tác vào collection `audit_logs`."""

from typing import Any

from pymongo.asynchronous.database import AsyncDatabase

from app.core.time import utcnow
from app.db import collections


class AuditLogger:
    """Ghi một bản ghi audit cho mỗi thao tác thay đổi dữ liệu quan trọng; dùng chung cho mọi feature."""

    def __init__(self, db: AsyncDatabase) -> None:
        self._col = db[collections.AUDIT_LOGS]

    async def record(
        self,
        *,
        actor_id: str | None,
        action: str,
        resource: str,
        resource_id: str | None,
        changes: dict[str, Any] | None = None,
    ) -> None:
        """Ghi audit log.

        Tham số:
            actor_id: id người thực hiện (None nếu hệ thống/seed).
            action: hằng trong `actions.py`.
            resource: loại đối tượng bị tác động (`employee`, `department`...).
            resource_id: id đối tượng bị tác động.
            changes: các trường đã đổi, dạng `{field: {"from": ..., "to": ...}}`; không chứa mật khẩu/hash.
        """
        await self._col.insert_one(
            {
                "actor_id": actor_id,
                "action": action,
                "resource": resource,
                "resource_id": resource_id,
                "changes": changes or {},
                "created_at": utcnow(),
            }
        )
