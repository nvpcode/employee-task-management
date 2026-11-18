"""Nghiệp vụ lịch làm việc: liệt kê, tạo, cập nhật (docs/spec.md §3.6). Router đã giới hạn HR/ADMIN."""

from typing import Any

from app.core.errors import conflict, not_found
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.schedules.mappers import to_schedule_out
from app.features.schedules.repository import ScheduleRepository
from app.features.schedules.schemas import ScheduleCreate, ScheduleOut, ScheduleUpdate
from app.shared.audit_diff import diff_changes
from app.shared.object_id import parse_object_id
from app.shared.pagination import Page, PageParams


class ScheduleService:
    """Nghiệp vụ lịch làm việc; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(self, schedules: ScheduleRepository, audit: AuditLogger) -> None:
        self._schedules = schedules
        self._audit = audit

    async def list_schedules(self, params: PageParams) -> Page[ScheduleOut]:
        docs, total = await self._schedules.search(params.skip, params.limit)
        return Page.build([to_schedule_out(doc) for doc in docs], params, total)

    async def create_schedule(self, actor: AuthUser, data: ScheduleCreate) -> ScheduleOut:
        """Tạo lịch. Lịch đầu tiên luôn là mặc định; đặt lịch mới là mặc định thì lịch mặc định cũ bị bỏ cờ."""
        now = utcnow()
        existing_default = await self._schedules.get_default()
        document = {
            **data.model_dump(),
            "is_default": data.is_default or existing_default is None,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        created = await self._schedules.insert(document)
        if created["is_default"]:
            await self._schedules.clear_default_except(created["_id"])

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.SCHEDULE_CREATE,
            resource="schedule",
            resource_id=str(created["_id"]),
            changes={"name": {"to": created["name"]}, "checkin_deadline": {"to": created["checkin_deadline"]}},
        )
        return to_schedule_out(created)

    async def update_schedule(self, actor: AuthUser, schedule_id: str, data: ScheduleUpdate) -> ScheduleOut:
        """Cập nhật lịch. Không cho bỏ cờ mặc định hay ngừng dùng lịch mặc định duy nhất (luôn phải có một lịch mặc định)."""
        target = await self._get_or_404(schedule_id)
        fields = data.model_dump(exclude_unset=True)
        if not fields:
            return to_schedule_out(target)

        self._guard_default_invariant(target, fields)
        audit_changes = diff_changes(target, fields)
        fields["updated_at"] = utcnow()
        updated = await self._schedules.update(target["_id"], fields)
        if updated is None:
            raise not_found("Lịch làm việc")
        if fields.get("is_default") is True:
            await self._schedules.clear_default_except(target["_id"])

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.SCHEDULE_UPDATE,
            resource="schedule",
            resource_id=str(target["_id"]),
            changes=audit_changes,
        )
        return to_schedule_out(updated)

    async def _get_or_404(self, schedule_id: str) -> dict[str, Any]:
        target = await self._schedules.get_by_id(parse_object_id(schedule_id, "Lịch làm việc"))
        if target is None:
            raise not_found("Lịch làm việc")
        return target

    @staticmethod
    def _guard_default_invariant(target: dict[str, Any], fields: dict[str, Any]) -> None:
        """Lịch mặc định hiện tại không được bỏ cờ mặc định hoặc ngừng hoạt động (phải chuyển cờ sang lịch khác trước)."""
        if not target.get("is_default"):
            return
        if fields.get("is_default") is False or fields.get("is_active") is False:
            raise conflict(
                "DEFAULT_SCHEDULE_REQUIRED",
                "Đây là lịch mặc định. Hãy đặt một lịch khác làm mặc định trước khi bỏ hoặc ngừng lịch này.",
            )
