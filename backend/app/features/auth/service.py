"""Nghiệp vụ xác thực: đăng nhập (kèm khóa tạm khi sai nhiều lần) và đổi mật khẩu (docs/spec.md §3.1).

Việc băm/kiểm tra Argon2 tốn CPU (~50 ms) nên luôn chạy qua `asyncio.to_thread` để không chặn event loop.
"""

import asyncio
from datetime import timedelta
from typing import Any

from app.core.config import Settings
from app.core.errors import account_locked, invalid_credentials, not_found, validation_error
from app.core.password_policy import validate_password_policy
from app.core.principal import AuthUser
from app.core.security import (
    create_access_token,
    hash_password,
    password_needs_rehash,
    verify_dummy_password,
    verify_password,
)
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.auth.login_log_repository import LoginLogRepository
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus
from app.shared.object_id import parse_object_id


class AuthService:
    """Đăng nhập/đổi mật khẩu; mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        employees: EmployeeRepository,
        login_logs: LoginLogRepository,
        audit: AuditLogger,
        settings: Settings,
    ) -> None:
        self._employees = employees
        self._login_logs = login_logs
        self._audit = audit
        self._settings = settings

    async def login(
        self, email: str, password: str, *, ip: str | None, user_agent: str | None
    ) -> tuple[dict[str, Any], str]:
        """Xác thực và trả về `(document nhân viên, token phiên)`.

        Lỗi:
            INVALID_CREDENTIALS: sai email/mật khẩu hoặc tài khoản bị vô hiệu hóa (cố ý không phân biệt).
            ACCOUNT_LOCKED: đang bị khóa tạm do đăng nhập sai nhiều lần.
        """
        email = email.strip().lower()
        employee = await self._employees.get_by_email(email)

        if employee is None:
            # Vẫn tốn thời gian như một lần xác minh thật để không lộ email có tồn tại hay không.
            await asyncio.to_thread(verify_dummy_password, password)
            await self._log(None, email, False, "unknown_email", ip, user_agent)
            raise invalid_credentials()

        now = utcnow()
        locked_until = employee.get("locked_until")
        if locked_until is not None and locked_until > now:
            await self._log(employee["_id"], email, False, "locked", ip, user_agent)
            raise account_locked(locked_until.isoformat())

        if employee["status"] != EmploymentStatus.ACTIVE.value:
            await asyncio.to_thread(verify_dummy_password, password)
            await self._log(employee["_id"], email, False, "inactive", ip, user_agent)
            raise invalid_credentials()

        is_valid = await asyncio.to_thread(verify_password, employee["password_hash"], password)
        if not is_valid:
            await self._register_failed_login(employee)
            await self._log(employee["_id"], email, False, "bad_password", ip, user_agent)
            raise invalid_credentials()

        await self._on_login_success(employee, password)
        await self._log(employee["_id"], email, True, "ok", ip, user_agent)
        return employee, self._issue_token(employee)

    async def change_password(
        self, user: AuthUser, current_password: str, new_password: str
    ) -> tuple[dict[str, Any], str]:
        """Đổi mật khẩu của chính mình; trả `(document mới, token mới)` vì các phiên cũ bị thu hồi."""
        employee = await self._employees.get_by_id(parse_object_id(user.id, "Tài khoản"))
        if employee is None:
            raise not_found("Tài khoản")

        is_valid = await asyncio.to_thread(verify_password, employee["password_hash"], current_password)
        if not is_valid:
            raise validation_error("Mật khẩu hiện tại không đúng.", {"field": "current_password"})
        validate_password_policy(new_password, field="new_password")

        new_hash = await asyncio.to_thread(hash_password, new_password)
        updated = await self._employees.update_password(employee["_id"], new_hash, utcnow())
        if updated is None:
            raise not_found("Tài khoản")

        # Không ghi hash/mật khẩu vào audit, chỉ ghi sự kiện đã đổi.
        await self._audit.record(
            actor_id=user.id,
            action=audit_actions.PASSWORD_CHANGE,
            resource="employee",
            resource_id=user.id,
        )
        return updated, self._issue_token(updated)

    # --- Hàm phụ ---

    def _issue_token(self, employee: dict[str, Any]) -> str:
        """Tạo token phiên gắn với `token_version` hiện tại của tài khoản."""
        return create_access_token(
            subject=str(employee["_id"]),
            token_version=int(employee.get("token_version", 0)),
            secret=self._settings.jwt_secret,
            expires_minutes=self._settings.jwt_expire_minutes,
            now=utcnow(),
        )

    async def _register_failed_login(self, employee: dict[str, Any]) -> None:
        """Tăng bộ đếm sai; đạt ngưỡng thì khóa tạm. Lần sai đạt ngưỡng vẫn báo sai mật khẩu, lần sau mới báo khóa."""
        attempts = await self._employees.increment_failed_logins(employee["_id"])
        if attempts >= self._settings.login_max_failed_attempts:
            lock_until = utcnow() + timedelta(minutes=self._settings.login_lock_minutes)
            await self._employees.lock_account(employee["_id"], lock_until)

    async def _on_login_success(self, employee: dict[str, Any], password: str) -> None:
        """Xóa trạng thái sai/khóa và băm lại mật khẩu nếu hash đang dùng tham số cũ."""
        if employee.get("failed_login_attempts") or employee.get("locked_until"):
            await self._employees.reset_login_state(employee["_id"])
        if password_needs_rehash(employee["password_hash"]):
            new_hash = await asyncio.to_thread(hash_password, password)
            await self._employees.set_password_hash(employee["_id"], new_hash)

    async def _log(
        self,
        user_id: Any,
        email: str,
        success: bool,
        reason: str,
        ip: str | None,
        user_agent: str | None,
    ) -> None:
        await self._login_logs.record(
            user_id=user_id, email=email, success=success, reason=reason, ip=ip, user_agent=user_agent
        )
