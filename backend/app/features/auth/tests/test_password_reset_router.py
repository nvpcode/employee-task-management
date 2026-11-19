"""Test endpoint quên/đặt lại mật khẩu trên app tối giản: dịch vụ giả, email giả, không cần DB/Redis/SMTP."""

from datetime import timedelta

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.rate_limit import get_rate_limit_store
from app.core.time import utcnow
from app.features.auth.csrf import csrf_protect
from app.features.auth.deps import get_password_reset_service, get_reset_email_sender
from app.features.auth.password_reset_service import FORGOT_PASSWORD_MESSAGE, PasswordResetService, PendingReset
from app.features.auth.router import router
from app.features.auth.tests.fakes import FakeAudit, FakeEmployees, FakeResets, make_employee, make_settings


class NeverLimitedStore:
    """Kho đếm giả cho rate limit: mỗi khóa luôn chỉ có một lượt nên không bao giờ vượt ngưỡng.

    Cần vì dependency rate limit của route vẫn được giải ra; nếu không thay thế, nó sẽ import và kết nối thư viện Redis thật,
    khiến test phụ thuộc vào môi trường (máy không cài `redis` thì hỏng). Hành vi rate limit có test riêng ở `core/tests`.
    """

    async def incr(self, name: str) -> int:
        return 1

    async def expire(self, name: str, time: int) -> bool:
        return True

    async def ttl(self, name: str) -> int:
        return 0


class Harness:
    def __init__(self) -> None:
        self.sent: list[PendingReset] = []
        self.employees = FakeEmployees(
            make_employee("an@example.com"), make_employee("nghi@example.com", status="inactive")
        )
        self.resets = FakeResets()
        settings = make_settings()
        self.service = PasswordResetService(self.employees, self.resets, FakeAudit(), settings)  # type: ignore[arg-type]

        app = FastAPI()
        register_exception_handlers(app)
        app.include_router(router, prefix="/api/v1", dependencies=[Depends(csrf_protect)])
        app.dependency_overrides[get_password_reset_service] = lambda: self.service
        app.dependency_overrides[get_reset_email_sender] = lambda: self._send
        app.dependency_overrides[get_settings] = lambda: settings
        app.dependency_overrides[get_rate_limit_store] = lambda: NeverLimitedStore()
        self.client = TestClient(app)

    async def _send(self, settings: Settings, pending: PendingReset) -> None:
        self.sent.append(pending)


@pytest.fixture
def harness() -> Harness:
    return Harness()


def test_forgot_password_response_is_identical_for_unknown_inactive_and_active(harness: Harness) -> None:
    responses = [
        harness.client.post("/api/v1/auth/forgot-password", json={"email": email})
        for email in ("la@example.com", "nghi@example.com", "an@example.com")
    ]
    assert {(r.status_code, r.json()["message"]) for r in responses} == {(202, FORGOT_PASSWORD_MESSAGE)}
    assert len({r.text for r in responses}) == 1  # thân phản hồi giống hệt từng byte
    assert [p.email for p in harness.sent] == ["an@example.com"]  # chỉ tài khoản active được gửi thư


def test_forgot_password_works_with_stale_session_cookie_without_csrf_header(harness: Harness) -> None:
    response = harness.client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "an@example.com"},
        headers={"Cookie": "access_token=het-han; csrf_token=abc"},
    )
    assert response.status_code == 202


def test_reset_password_end_to_end_and_token_reuse(harness: Harness) -> None:
    harness.client.post("/api/v1/auth/forgot-password", json={"email": "an@example.com"})
    token = harness.sent[0].token

    ok = harness.client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "MatKhauMoi98765"})
    assert ok.status_code == 204
    assert "set-cookie" not in ok.headers  # không tự đăng nhập

    again = harness.client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "MatKhauMoi98765"})
    assert again.status_code == 400
    assert again.json()["code"] == "INVALID_RESET_TOKEN"


def test_verify_reset_token_true_then_reset_still_works(harness: Harness) -> None:
    harness.client.post("/api/v1/auth/forgot-password", json={"email": "an@example.com"})
    token = harness.sent[0].token

    first = harness.client.post("/api/v1/auth/reset-password/verify", json={"token": token})
    second = harness.client.post("/api/v1/auth/reset-password/verify", json={"token": token})
    assert (first.status_code, first.json()) == (200, {"valid": True})
    assert second.json() == {"valid": True}  # kiểm tra không tiêu thụ token

    ok = harness.client.post("/api/v1/auth/reset-password", json={"token": token, "new_password": "MatKhauMoi98765"})
    assert ok.status_code == 204

    used = harness.client.post("/api/v1/auth/reset-password/verify", json={"token": token})
    assert (used.status_code, used.json()) == (200, {"valid": False})


def test_verify_reset_token_bad_and_expired_give_identical_200(harness: Harness) -> None:
    harness.client.post("/api/v1/auth/forgot-password", json={"email": "an@example.com"})
    expired_token = harness.sent[0].token
    harness.resets.docs[0]["expires_at"] = utcnow() - timedelta(seconds=1)

    bad = harness.client.post("/api/v1/auth/reset-password/verify", json={"token": "token-bay-ra"})
    expired = harness.client.post("/api/v1/auth/reset-password/verify", json={"token": expired_token})
    assert bad.status_code == expired.status_code == 200
    assert bad.text == expired.text  # không lộ lý do
    assert bad.json() == {"valid": False}


def test_verify_reset_token_works_with_stale_session_cookie_without_csrf_header(harness: Harness) -> None:
    response = harness.client.post(
        "/api/v1/auth/reset-password/verify",
        json={"token": "bat-ky"},
        headers={"Cookie": "access_token=het-han; csrf_token=abc"},
    )
    assert response.status_code == 200


def test_reset_password_rejects_weak_password_with_422(harness: Harness) -> None:
    harness.client.post("/api/v1/auth/forgot-password", json={"email": "an@example.com"})
    response = harness.client.post(
        "/api/v1/auth/reset-password", json={"token": harness.sent[0].token, "new_password": "yeu"}
    )
    assert response.status_code == 422
