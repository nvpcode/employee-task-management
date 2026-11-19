"""Test gửi email: phân loại lỗi tạm thời/vĩnh viễn (TC09), chuyển hướng khi thử, luồng STARTTLS + đăng nhập."""

import smtplib
import socket
import ssl
from typing import Any

import pytest

from app.core.config import Settings
from app.features.notifications import mailer
from app.features.notifications.mailer import (
    OutgoingEmail,
    PermanentEmailError,
    TransientEmailError,
    apply_redirect,
    classify_smtp_error,
    send_email,
)

EMAIL = OutgoingEmail("lan@example.com", "Chủ đề", "Nội dung", "<p>Nội dung</p>")


def make_settings(**overrides: Any) -> Settings:
    base = {"jwt_secret": "x" * 32, "smtp_host": "smtp.test", "smtp_from": "EDTMS <no-reply@test.example>"}
    return Settings(_env_file=None, **{**base, **overrides})


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (smtplib.SMTPAuthenticationError(535, b"bad credentials"), PermanentEmailError),
        (smtplib.SMTPSenderRefused(550, b"no", "a@b"), PermanentEmailError),
        (smtplib.SMTPRecipientsRefused({"a@b": (550, b"no such user")}), PermanentEmailError),
        (smtplib.SMTPRecipientsRefused({"a@b": (451, b"try later")}), TransientEmailError),
        (smtplib.SMTPResponseException(421, "busy"), TransientEmailError),
        (smtplib.SMTPResponseException(554, "rejected"), PermanentEmailError),
        (smtplib.SMTPServerDisconnected("gone"), TransientEmailError),
        (socket.timeout("timed out"), TransientEmailError),
        (ConnectionRefusedError("refused"), TransientEmailError),
        (ssl.SSLError("handshake"), PermanentEmailError),
        (ValueError("bug"), PermanentEmailError),
    ],
)
def test_error_classification(error: BaseException, expected: type[Exception]) -> None:
    assert classify_smtp_error(error) is expected


def test_redirect_rewrites_recipient_and_keeps_original_visible() -> None:
    redirected = apply_redirect(EMAIL, "me@example.com")
    assert redirected.to == "me@example.com"
    assert "lan@example.com" in redirected.subject
    assert "lan@example.com" in redirected.text


def test_no_redirect_leaves_email_untouched() -> None:
    assert apply_redirect(EMAIL, "") == EMAIL


def test_missing_smtp_config_is_permanent_not_retried() -> None:
    with pytest.raises(PermanentEmailError):
        send_email(make_settings(smtp_host=""), EMAIL)


class FakeSMTP:
    """Thay thế smtplib.SMTP: ghi lại các bước gọi để kiểm tra luồng."""

    calls: list[str] = []
    raise_on_send: BaseException | None = None

    def __init__(self, host: str, port: int, timeout: int) -> None:
        FakeSMTP.calls = [f"connect {host}:{port} timeout={timeout}"]

    def __enter__(self) -> "FakeSMTP":
        return self

    def __exit__(self, *_: object) -> None:
        FakeSMTP.calls.append("close")

    def starttls(self, context: object) -> None:
        FakeSMTP.calls.append("starttls")

    def login(self, user: str, password: str) -> None:
        FakeSMTP.calls.append(f"login {user}")

    def send_message(self, message: Any) -> None:
        if FakeSMTP.raise_on_send:
            raise FakeSMTP.raise_on_send
        FakeSMTP.calls.append(f"send to={message['To']}")


@pytest.fixture(autouse=True)
def fake_smtp(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeSMTP.raise_on_send = None
    monkeypatch.setattr(mailer.smtplib, "SMTP", FakeSMTP)


def test_send_uses_starttls_login_and_returns_message_id() -> None:
    message_id = send_email(make_settings(smtp_username="user", smtp_password="secret"), EMAIL)
    assert FakeSMTP.calls == ["connect smtp.test:587 timeout=15", "starttls", "login user", "send to=lan@example.com", "close"]
    assert message_id.startswith("<") and message_id.endswith(">")
    assert "test.example" in message_id  # Message-ID lấy miền của địa chỉ gửi


def test_port_465_uses_implicit_ssl_without_starttls(monkeypatch: pytest.MonkeyPatch) -> None:
    """Gmail cổng 465: kết nối SMTPS ngay, không gọi STARTTLS dù biến STARTTLS vẫn mặc định bật."""
    used: list[str] = []

    class FakeSMTPSSL(FakeSMTP):
        def __init__(self, host: str, port: int, timeout: int) -> None:
            super().__init__(host, port, timeout)
            used.append("ssl")

    monkeypatch.setattr(mailer.smtplib, "SMTP_SSL", FakeSMTPSSL)
    send_email(make_settings(smtp_port=465, smtp_username="user", smtp_password="secret"), EMAIL)
    assert used == ["ssl"]
    assert "starttls" not in FakeSMTP.calls and "login user" in FakeSMTP.calls


def test_send_applies_redirect_from_settings() -> None:
    send_email(make_settings(email_redirect_to="me@example.com"), EMAIL)
    assert "send to=me@example.com" in FakeSMTP.calls


def test_transport_failure_is_wrapped_as_transient_error() -> None:
    FakeSMTP.raise_on_send = smtplib.SMTPServerDisconnected("dropped")
    with pytest.raises(TransientEmailError):
        send_email(make_settings(), EMAIL)


def test_auth_failure_is_wrapped_as_permanent_error_without_leaking_password() -> None:
    FakeSMTP.raise_on_send = smtplib.SMTPAuthenticationError(535, b"bad credentials")
    with pytest.raises(PermanentEmailError) as info:
        send_email(make_settings(smtp_password="super-secret"), EMAIL)
    assert "super-secret" not in str(info.value)
