"""Test phân quyền xem nhật ký: chỉ ADMIN, và mọi endpoint đều đi qua cổng đó."""

import pytest

from app.core.errors import AppError
from app.core.principal import AuthUser
from app.core.roles import Role
from app.features.audit.deps import require_admin
from app.features.audit.router import router


def make_user(role: Role) -> AuthUser:
    return AuthUser(
        id="u1", role=role, full_name="Người thử", email="t@example.com", department_id=None, must_change_password=False
    )


async def test_admin_passes() -> None:
    user = make_user(Role.ADMIN)
    assert await require_admin(user=user) is user


@pytest.mark.parametrize("role", [Role.HR, Role.MANAGER, Role.EMPLOYEE])
async def test_other_roles_get_403(role: Role) -> None:
    with pytest.raises(AppError) as exc_info:
        await require_admin(user=make_user(role))
    assert exc_info.value.status_code == 403
    assert exc_info.value.code == "FORBIDDEN_ROLE"


def test_router_applies_admin_gate_to_every_endpoint() -> None:
    gates = [dep.dependency for dep in router.dependencies]
    assert require_admin in gates
    paths = {route.path for route in router.routes}
    assert paths == {"/audit-logs", "/audit-logs/actions", "/login-logs"}
