"""Nghiệp vụ ngày lễ: liệt kê, thêm, xóa (docs/spec.md §3.6). Thêm/xóa chỉ HR/ADMIN (router đã chặn)."""

from pymongo.errors import DuplicateKeyError

from app.core.errors import duplicate_unique, not_found
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.holidays.mappers import to_holiday_out
from app.features.holidays.repository import HolidayRepository
from app.features.holidays.schemas import SCOPE_COMPANY, HolidayCreate, HolidayListQuery, HolidayOut
from app.shared.object_id import parse_object_id
from app.shared.pagination import Page, PageParams


class HolidayService:
    """Nghiệp vụ ngày lễ; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(self, holidays: HolidayRepository, audit: AuditLogger) -> None:
        self._holidays = holidays
        self._audit = audit

    async def list_holidays(self, filters: HolidayListQuery, params: PageParams) -> Page[HolidayOut]:
        docs, total = await self._holidays.search(filters.year, params.skip, params.limit)
        return Page.build([to_holiday_out(doc) for doc in docs], params, total)

    async def create_holiday(self, actor: AuthUser, data: HolidayCreate) -> HolidayOut:
        """Thêm ngày lễ; mỗi ngày chỉ có một bản ghi cho phạm vi toàn công ty."""
        document = {
            "date": data.date.isoformat(),
            "name": data.name,
            "scope": SCOPE_COMPANY,
            "created_at": utcnow(),
        }
        try:
            created = await self._holidays.insert(document)
        except DuplicateKeyError as exc:
            raise duplicate_unique("date", "Ngày này đã được khai báo là ngày lễ.") from exc

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.HOLIDAY_CREATE,
            resource="holiday",
            resource_id=str(created["_id"]),
            changes={"date": {"to": created["date"]}, "name": {"to": created["name"]}},
        )
        return to_holiday_out(created)

    async def delete_holiday(self, actor: AuthUser, holiday_id: str) -> None:
        """Xóa ngày lễ. Lịch sử check-in đã ghi trước đó không bị ảnh hưởng (bản ghi check-in là sự thật đã xảy ra)."""
        target = await self._holidays.get_by_id(parse_object_id(holiday_id, "Ngày lễ"))
        if target is None or not await self._holidays.delete(target["_id"]):
            raise not_found("Ngày lễ")

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.HOLIDAY_DELETE,
            resource="holiday",
            resource_id=str(target["_id"]),
            changes={"date": {"from": target["date"]}, "name": {"from": target["name"]}},
        )
