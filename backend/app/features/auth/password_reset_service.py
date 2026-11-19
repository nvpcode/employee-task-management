"""Nghiệp vụ quên mật khẩu bằng email (docs/spec.md §3.1, §11.1).

Hai bước tách biệt:
  1. `request_reset`: tạo token cho tài khoản đang hoạt động. Trả None cho mọi trường hợp khác, và nơi gọi PHẢI
     trả cùng một phản hồi cho cả hai nhánh để không lộ tài khoản có tồn tại hay không.
  2. `reset_password`: kiểm tra token một lần, đặt mật khẩu mới, thu hồi phiên cũ.
Ngoài ra `is_token_usable` cho trang đặt lại kiểm tra liên kết lúc mở mà không tiêu thụ token.

Không ghi token hoặc mật khẩu vào log/audit.
"""

import asyncio
from dataclasses import dataclass

from bson import ObjectId

from app.core.config import Settings
from app.core.errors import invalid_reset_token
from app.core.password_policy import validate_password_policy
from app.core.security import hash_password
from app.core.time import utcnow
from app.features.audit import AuditLogger
from app.features.audit import actions as audit_actions
from app.features.auth.password_reset_repository import PasswordResetRepository
from app.features.auth.password_reset_tokens import compute_expiry, generate_reset_token, hash_reset_token
from app.features.employees.repository import EmployeeRepository
from app.features.employees.schemas import EmploymentStatus

# Thông điệp chung cho `forgot-password`, dùng cho mọi trường hợp (có/không có tài khoản).
FORGOT_PASSWORD_MESSAGE = "Nếu email tồn tại trong hệ thống, chúng tôi đã gửi hướng dẫn đặt lại mật khẩu."


@dataclass(frozen=True)
class PendingReset:
    """Thông tin để gửi email đặt lại mật khẩu; giữ token thô trong bộ nhớ."""

    employee_id: str
    email: str
    full_name: str
    token: str

    def __repr__(self) -> str:
        # Tránh lộ token/email nếu đối tượng lỡ bị đưa vào log hoặc traceback.
        return f"PendingReset(employee_id={self.employee_id!r})"


class PasswordResetService:
    """Mỗi request dựng một instance (xem `deps.py`)."""

    def __init__(
        self,
        employees: EmployeeRepository,
        resets: PasswordResetRepository,
        audit: AuditLogger,
        settings: Settings,
    ) -> None:
        self._employees = employees
        self._resets = resets
        self._audit = audit
        self._settings = settings

    async def request_reset(self, email: str) -> PendingReset | None:
        """Tạo token cho tài khoản `active`; email lạ hoặc tài khoản bị vô hiệu hóa trả None (không làm gì)."""
        employee = await self._employees.get_by_email(email.strip().lower())
        if employee is None or employee.get("status") != EmploymentStatus.ACTIVE.value:
            return None

        now = utcnow()
        # Vô hiệu hóa token cũ trước khi phát hành token mới: chỉ liên kết trong email mới nhất dùng được.
        await self._resets.invalidate_pending(employee["_id"], now)
        token = generate_reset_token()
        await self._resets.insert(
            token_hash=hash_reset_token(token),
            employee_id=employee["_id"],
            created_at=now,
            expires_at=compute_expiry(now, self._settings.password_reset_expire_minutes),
        )
        return PendingReset(
            employee_id=str(employee["_id"]),
            email=employee["email"],
            full_name=employee.get("full_name", ""),
            token=token,
        )

    async def is_token_usable(self, token: str) -> bool:
        """Kiểm tra token có còn đặt lại được mật khẩu không, CHỈ ĐỌC (không tiêu thụ token).

        Dùng khi mở trang đặt lại để báo liên kết hỏng ngay, thay vì để người dùng gõ mật khẩu hai lần rồi mới biết.
        Trả về bool duy nhất, không phân biệt sai/hết hạn/đã dùng/tài khoản ngừng hoạt động, để không lộ thông tin
        cho người dò token. Điều kiện khớp `reset_password` (gồm cả trạng thái tài khoản) để form chỉ hiện khi gửi được.
        """
        record = await self._resets.find_usable(hash_reset_token(token), utcnow())
        if record is None:
            return False
        employee = await self._employees.get_by_id(record["employee_id"])
        return employee is not None and employee.get("status") == EmploymentStatus.ACTIVE.value

    async def reset_password(self, token: str, new_password: str) -> None:
        """Đặt mật khẩu mới bằng token. Không đăng nhập hộ: người dùng phải đăng nhập lại.

        Lỗi:
            VALIDATION_ERROR: mật khẩu mới không đạt chính sách (token CHƯA bị tiêu thụ nên người dùng sửa và thử lại được).
            INVALID_RESET_TOKEN: token sai/hết hạn/đã dùng (không phân biệt), hoặc tài khoản không còn hoạt động.
        """
        validate_password_policy(new_password, field="new_password")
        # Băm Argon2 (tốn CPU) làm trước khi tiêu thụ token để khoảng cách từ lúc đánh dấu "đã dùng" tới lúc đặt mật khẩu ngắn.
        new_hash = await asyncio.to_thread(hash_password, new_password)

        record = await self._resets.consume(hash_reset_token(token), utcnow())
        if record is None:
            raise invalid_reset_token()

        employee_id: ObjectId = record["employee_id"]
        employee = await self._employees.get_by_id(employee_id)
        if employee is None or employee.get("status") != EmploymentStatus.ACTIVE.value:
            raise invalid_reset_token()

        # `update_password` tăng token_version (thu hồi mọi phiên cũ) và bỏ cờ must_change_password.
        updated = await self._employees.update_password(employee_id, new_hash, utcnow())
        if updated is None:
            raise invalid_reset_token()
        # Mở khóa luôn: người vừa chứng minh sở hữu email không nên còn bị khóa do đoán sai trước đó.
        await self._employees.reset_login_state(employee_id)

        # Chỉ ghi sự kiện, không ghi token/mật khẩu/hash.
        await self._audit.record(
            actor_id=str(employee_id),
            action=audit_actions.PASSWORD_RESET,
            resource="employee",
            resource_id=str(employee_id),
        )
