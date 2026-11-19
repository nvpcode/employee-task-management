"""Xem nhật ký thay đổi và nhật ký đăng nhập: dựng truy vấn, tra tên cả trang, ghép kết quả."""

from app.features.audit.action_labels import list_action_options
from app.features.audit.mappers import to_audit_out, to_login_out
from app.features.audit.queries import build_audit_query, build_login_query
from app.features.audit.read_repository import AuditReadRepository
from app.features.audit.read_schemas import (
    ActionOption,
    AuditLogFilter,
    AuditLogOut,
    LoginLogFilter,
    LoginLogOut,
)
from app.shared.pagination import Page, PageParams


class AuditReadService:
    """Quyền (chỉ ADMIN) đã được chặn ở router bằng `require_roles`; lớp này không phân nhánh theo vai trò."""

    def __init__(self, repository: AuditReadRepository, tz_name: str) -> None:
        self._repo = repository
        self._tz = tz_name

    async def list_audit_logs(self, filters: AuditLogFilter, params: PageParams) -> Page[AuditLogOut]:
        docs, total = await self._repo.search_audit(build_audit_query(filters, self._tz), params.skip, params.limit)
        actor_names = await self._repo.employee_names(d["actor_id"] for d in docs if d.get("actor_id"))
        resource_names = await self._repo.resource_names((d["resource"], d.get("resource_id")) for d in docs)
        items = [to_audit_out(doc, actor_names, resource_names) for doc in docs]
        return Page.build(items, params, total)

    def list_actions(self) -> list[ActionOption]:
        return [ActionOption(code=code, label=label) for code, label in list_action_options()]

    async def list_login_logs(self, filters: LoginLogFilter, params: PageParams) -> Page[LoginLogOut]:
        docs, total = await self._repo.search_logins(build_login_query(filters, self._tz), params.skip, params.limit)
        user_names = await self._repo.employee_names(d["user_id"] for d in docs if d.get("user_id"))
        return Page.build([to_login_out(doc, user_names) for doc in docs], params, total)
