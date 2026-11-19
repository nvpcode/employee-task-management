"""Nghiệp vụ quản trị thông báo: xem nhật ký theo phạm vi, đếm cho báo cáo, đổi quy tắc, gửi lại (docs/spec.md §3.7, §10, §11.1).

Khác `sender.py`/`planner.py` (chạy nền), lớp này phục vụ request HTTP. Cố ý KHÔNG đẩy việc vào Celery: gửi lại chỉ đặt
thông báo về `pending`, tick của Beat sẽ tự đưa các `pending` quá cũ vào hàng đợi (`logs_repository.find_stuck`).
"""

from bson import ObjectId

from app.core.errors import conflict, forbidden_role, not_found
from app.core.principal import AuthUser
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.employees.repository import EmployeeRepository
from app.features.employees.scope import visible_employee_ids
from app.features.notifications.admin_queries import build_log_query, summarize
from app.features.notifications.admin_schemas import (
    NotificationListQuery,
    NotificationOut,
    NotificationSummaryOut,
    NotificationSummaryQuery,
    RuleOut,
    RuleUpdate,
)
from app.features.notifications.logs_admin_repository import NotificationLogAdminRepository
from app.features.notifications.mappers import people_in, to_notification_out, to_rule_out
from app.features.notifications.permissions import can_manage, can_view_logs
from app.features.notifications.rule_changes import diff_rule
from app.features.notifications.rules_admin_repository import NotificationRuleAdminRepository
from app.features.notifications.schemas import LogStatus
from app.shared.object_id import parse_object_id, to_object_id
from app.shared.pagination import Page, PageParams


class NotificationAdminService:
    """Mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        logs: NotificationLogAdminRepository,
        rules: NotificationRuleAdminRepository,
        employees: EmployeeRepository,
        audit: AuditLogger,
    ) -> None:
        self._logs = logs
        self._rules = rules
        self._employees = employees
        self._audit = audit

    # --- Nhật ký gửi ---

    async def list_logs(
        self, actor: AuthUser, filters: NotificationListQuery, params: PageParams
    ) -> Page[NotificationOut]:
        """Danh sách theo phạm vi: ADMIN tất cả, MANAGER chỉ thông báo liên quan mình và nhân viên trực tiếp."""
        self._require_view(actor)
        visible = await visible_employee_ids(actor, self._employees)
        query = build_log_query(
            visible_employee_ids=visible,
            employee_id=to_object_id(filters.employee_id),
            status=filters.status,
            from_date=filters.from_date,
            to_date=filters.to_date,
        )
        if query is None:
            return Page.build([], params, 0)
        docs, total = await self._logs.search(query, params.skip, params.limit)
        names = await self._names_of(people_in(docs))
        is_admin = can_manage(actor.role)
        return Page.build([to_notification_out(doc, names, is_admin=is_admin) for doc in docs], params, total)

    async def summary(self, actor: AuthUser, filters: NotificationSummaryQuery) -> NotificationSummaryOut:
        """Đếm theo trạng thái trong khoảng ngày, cùng quy tắc phạm vi với danh sách."""
        self._require_view(actor)
        visible = await visible_employee_ids(actor, self._employees)
        query = build_log_query(visible_employee_ids=visible, from_date=filters.from_date, to_date=filters.to_date)
        if query is None:  # không xảy ra khi không lọc nhân viên, giữ lại để an toàn nếu bộ lọc mở rộng sau này
            return summarize({})
        return summarize(await self._logs.count_by_status(query))

    async def retry(self, actor: AuthUser, log_id: str) -> NotificationOut:
        """Gửi lại một thông báo thất bại: đặt về `pending`, `attempts = 0`, xóa lỗi. Chỉ ADMIN."""
        self._require_manage(actor)
        oid = parse_object_id(log_id, "Thông báo")
        current = await self._logs.get(oid)
        if current is None:
            raise not_found("Thông báo")

        updated = await self._logs.reset_failed(oid, utcnow())
        if updated is None:
            # Cập nhật có điều kiện không khớp: thông báo không còn `failed` (người khác vừa gửi lại, hoặc chưa từng thất bại).
            raise conflict("NOTIFICATION_NOT_RETRYABLE", "Chỉ gửi lại được thông báo đang ở trạng thái thất bại.")

        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.NOTIFICATION_RETRY,
            resource="notification_log",
            resource_id=log_id,
            changes={
                "status": {"from": LogStatus.FAILED.value, "to": LogStatus.PENDING.value},
                "attempts": {"from": current.get("attempts", 0), "to": 0},
            },
        )
        names = await self._names_of(people_in([updated]))
        return to_notification_out(updated, names, is_admin=True)

    # --- Quy tắc nhắc ---

    async def list_rules(self, actor: AuthUser) -> list[RuleOut]:
        self._require_manage(actor)
        return [to_rule_out(doc) for doc in await self._rules.list_all()]

    async def update_rule(self, actor: AuthUser, code: str, update: RuleUpdate) -> RuleOut:
        """Đổi `enabled`/`time` của một quy tắc và ghi audit (docs/spec.md §11.1). Không có gì đổi thì không ghi DB, không audit."""
        self._require_manage(actor)
        current = await self._rules.get_by_code(code)
        if current is None:
            raise not_found("Quy tắc nhắc")

        changes = diff_rule(current, update)
        if not changes:
            return to_rule_out(current)

        saved = await self._rules.update_fields(code, {field: change["to"] for field, change in changes.items()}, utcnow())
        if saved is None:  # quy tắc bị xóa giữa hai lần truy vấn
            raise not_found("Quy tắc nhắc")
        await self._audit.record(
            actor_id=actor.id,
            action=audit_actions.NOTIFICATION_RULE_UPDATE,
            resource="notification_rule",
            resource_id=code,
            changes=changes,
        )
        return to_rule_out(saved)

    # --- Hàm phụ ---

    @staticmethod
    def _require_view(actor: AuthUser) -> None:
        if not can_view_logs(actor.role):
            raise forbidden_role("Chỉ Quản trị viên hoặc Quản lý được xem nhật ký email.")

    @staticmethod
    def _require_manage(actor: AuthUser) -> None:
        if not can_manage(actor.role):
            raise forbidden_role("Chỉ Quản trị viên được thực hiện thao tác này.")

    async def _names_of(self, employee_ids: set[ObjectId]) -> dict[ObjectId, str]:
        return {doc["_id"]: doc["full_name"] for doc in await self._employees.get_many(employee_ids)}

