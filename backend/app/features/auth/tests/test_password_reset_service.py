"""Test nghiệp vụ quên mật khẩu với bản giả trong bộ nhớ (không cần MongoDB/SMTP)."""

import asyncio
from datetime import timedelta

import pytest

from app.core.errors import AppError
from app.core.security import verify_password
from app.core.time import utcnow
from app.features.audit import actions as audit_actions
from app.features.auth.password_reset_service import PasswordResetService
from app.features.auth.password_reset_tokens import hash_reset_token
from app.features.auth.reset_email import build_reset_email, build_reset_link
from app.features.auth.tests.fakes import (
    FakeAudit,
    FakeEmployees,
    FakeResets,
    make_employee,
    make_settings,
)

NEW_PASSWORD = "MatKhauMoi98765"


def build(*people: dict) -> tuple[PasswordResetService, FakeEmployees, FakeResets, FakeAudit]:
    employees, resets, audit = FakeEmployees(*people), FakeResets(), FakeAudit()
    service = PasswordResetService(employees, resets, audit, make_settings())  # type: ignore[arg-type]
    return service, employees, resets, audit


async def test_unknown_and_inactive_emails_create_nothing() -> None:
    service, _, resets, _ = build(make_employee("nghi@example.com", status="inactive"))
    assert await service.request_reset("khong-ton-tai@example.com") is None
    assert await service.request_reset("nghi@example.com") is None
    assert resets.docs == []


async def test_active_email_creates_token_and_stores_only_hash() -> None:
    person = make_employee()
    service, _, resets, _ = build(person)

    pending = await service.request_reset("  AN@Example.com ")  # chuẩn hóa chữ hoa/khoảng trắng

    assert pending is not None
    assert len(resets.docs) == 1
    doc = resets.docs[0]
    assert doc["token_hash"] == hash_reset_token(pending.token)
    assert pending.token not in str(doc)  # token thô không nằm ở bất kỳ trường nào
    assert doc["used_at"] is None
    assert doc["expires_at"] - doc["created_at"] == timedelta(minutes=30)
    assert pending.token not in repr(pending)  # lỡ log đối tượng cũng không lộ token


async def test_new_request_invalidates_previous_token() -> None:
    service, _, _, _ = build(make_employee())
    first = await service.request_reset("an@example.com")
    second = await service.request_reset("an@example.com")
    assert first is not None and second is not None

    with pytest.raises(AppError) as error:
        await service.reset_password(first.token, NEW_PASSWORD)
    assert error.value.code == "INVALID_RESET_TOKEN"
    await service.reset_password(second.token, NEW_PASSWORD)  # token mới nhất vẫn dùng được


async def test_reset_sets_password_revokes_sessions_and_clears_lock() -> None:
    person = make_employee(locked=True)
    service, _, _, audit = build(person)
    pending = await service.request_reset("an@example.com")
    assert pending is not None
    version_before = person["token_version"]

    await service.reset_password(pending.token, NEW_PASSWORD)

    assert verify_password(person["password_hash"], NEW_PASSWORD)
    assert person["token_version"] == version_before + 1  # phiên cũ bị thu hồi
    assert person["must_change_password"] is False
    assert person["failed_login_attempts"] == 0 and person["locked_until"] is None
    assert [r["action"] for r in audit.records] == [audit_actions.PASSWORD_RESET]
    logged = str(audit.records)
    assert pending.token not in logged and NEW_PASSWORD not in logged


async def test_token_is_single_use() -> None:
    service, _, _, _ = build(make_employee())
    pending = await service.request_reset("an@example.com")
    assert pending is not None
    await service.reset_password(pending.token, NEW_PASSWORD)

    with pytest.raises(AppError) as error:
        await service.reset_password(pending.token, "MotMatKhauKhac123")
    assert error.value.code == "INVALID_RESET_TOKEN"
    assert error.value.status_code == 400


async def test_two_parallel_uses_only_one_succeeds() -> None:
    service, _, _, audit = build(make_employee())
    pending = await service.request_reset("an@example.com")
    assert pending is not None

    results = await asyncio.gather(
        service.reset_password(pending.token, NEW_PASSWORD),
        service.reset_password(pending.token, "MatKhauKhac12345"),
        return_exceptions=True,
    )

    failures = [r for r in results if isinstance(r, AppError)]
    assert len(failures) == 1 and failures[0].code == "INVALID_RESET_TOKEN"
    assert len(audit.records) == 1


async def test_expired_token_is_rejected_with_same_error() -> None:
    service, _, resets, _ = build(make_employee())
    pending = await service.request_reset("an@example.com")
    assert pending is not None
    resets.docs[0]["expires_at"] = utcnow() - timedelta(seconds=1)

    with pytest.raises(AppError) as error:
        await service.reset_password(pending.token, NEW_PASSWORD)
    assert error.value.code == "INVALID_RESET_TOKEN"


async def test_garbage_token_gives_same_error_as_expired() -> None:
    service, _, _, _ = build(make_employee())
    with pytest.raises(AppError) as error:
        await service.reset_password("token-bay-ra", NEW_PASSWORD)
    assert (error.value.status_code, error.value.code) == (400, "INVALID_RESET_TOKEN")


async def test_weak_password_is_rejected_without_burning_token() -> None:
    person = make_employee()
    old_hash = person["password_hash"]
    service, _, resets, _ = build(person)
    pending = await service.request_reset("an@example.com")
    assert pending is not None

    with pytest.raises(AppError) as error:
        await service.reset_password(pending.token, "ngan1")
    assert error.value.code == "VALIDATION_ERROR"
    assert person["password_hash"] == old_hash
    assert resets.docs[0]["used_at"] is None  # token chưa bị tiêu thụ, người dùng nhập lại được

    await service.reset_password(pending.token, NEW_PASSWORD)


async def test_account_deactivated_after_request_is_rejected() -> None:
    person = make_employee()
    service, _, _, _ = build(person)
    pending = await service.request_reset("an@example.com")
    assert pending is not None
    person["status"] = "inactive"

    with pytest.raises(AppError) as error:
        await service.reset_password(pending.token, NEW_PASSWORD)
    assert error.value.code == "INVALID_RESET_TOKEN"


async def test_email_has_link_expiry_and_no_password() -> None:
    service, _, _, _ = build(make_employee())
    pending = await service.request_reset("an@example.com")
    assert pending is not None
    link = build_reset_link("https://hr.example.com/", pending.token)

    email = build_reset_email(pending, link, 30)

    assert email.subject == "[Hệ thống công việc] Đặt lại mật khẩu"
    assert email.to == "an@example.com"
    assert link == f"https://hr.example.com/reset-password?token={pending.token}"
    for body in (email.text, email.html):
        assert link in body
        assert "30 phút" in body
        assert "bỏ qua email này" in body
        assert "không trả lời" in body
    # Không chứa mật khẩu nào (cả cũ lẫn mới).
    assert "MatKhauCu12345" not in email.text + email.html


async def test_verify_valid_token_is_true_and_does_not_consume_it() -> None:
    service, _, resets, _ = build(make_employee())
    pending = await service.request_reset("an@example.com")
    assert pending is not None

    assert await service.is_token_usable(pending.token) is True
    assert await service.is_token_usable(pending.token) is True  # gọi lại vẫn đúng: không tiêu thụ
    assert resets.docs[0]["used_at"] is None

    await service.reset_password(pending.token, NEW_PASSWORD)  # token vẫn dùng được sau khi kiểm tra


async def test_verify_garbage_expired_used_and_inactive_are_all_false() -> None:
    person = make_employee()
    service, _, resets, _ = build(person)
    assert await service.is_token_usable("token-bay-ra") is False

    expired = await service.request_reset("an@example.com")
    assert expired is not None
    resets.docs[-1]["expires_at"] = utcnow() - timedelta(seconds=1)
    assert await service.is_token_usable(expired.token) is False

    used = await service.request_reset("an@example.com")
    assert used is not None
    await service.reset_password(used.token, NEW_PASSWORD)
    assert await service.is_token_usable(used.token) is False

    pending = await service.request_reset("an@example.com")
    assert pending is not None
    person["status"] = "inactive"  # khớp `reset_password`: tài khoản ngừng hoạt động thì liên kết không dùng được
    assert await service.is_token_usable(pending.token) is False


def test_email_html_escapes_name() -> None:
    from app.features.auth.password_reset_service import PendingReset

    pending = PendingReset(employee_id="1", email="a@example.com", full_name="<b>An</b> & Co", token="abc")
    email = build_reset_email(pending, "https://x.example/reset-password?token=abc", 30)
    assert "<b>An</b>" not in email.html
    assert "&lt;b&gt;An&lt;/b&gt; &amp; Co" in email.html
