"""Chuyển document nhân viên sang các kiểu của phiên đăng nhập."""

from typing import Any

from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.auth.schemas import MeOut
from app.shared.object_id import to_str_id


def to_auth_user(doc: dict[str, Any]) -> AuthUser:
    """Dựng `AuthUser` (danh tính dùng nội bộ ở tầng service)."""
    return AuthUser(
        id=str(doc["_id"]),
        role=Role(doc["role"]),
        full_name=doc["full_name"],
        email=doc["email"],
        department_id=to_str_id(doc.get("department_id")),
        must_change_password=doc.get("must_change_password", False),
    )


def to_me_out(doc: dict[str, Any]) -> MeOut:
    """Dựng `MeOut` trả ra API cho `/auth/login`, `/auth/me`, `/auth/change-password`."""
    return MeOut(
        id=str(doc["_id"]),
        employee_code=doc["employee_code"],
        full_name=doc["full_name"],
        email=doc["email"],
        role=doc["role"],
        department_id=to_str_id(doc.get("department_id")),
        must_change_password=doc.get("must_change_password", False),
    )
