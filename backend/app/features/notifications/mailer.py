"""Gửi email qua SMTP và phân loại lỗi (docs/spec.md §9.2 bước 7, TC09). Đồng bộ (smtplib); nơi gọi chạy trong luồng riêng.

Phân loại lỗi quyết định cách xử lý:
  - `TransientEmailError`: lỗi tạm thời (mạng, timeout, máy chủ bận, mã 4xx) ⇒ gửi lại có backoff, có giới hạn số lần.
  - `PermanentEmailError`: lỗi vĩnh viễn (sai tài khoản, người nhận bị từ chối 5xx, thiếu cấu hình) ⇒ failed ngay, không thử lại.
"""

import smtplib
import socket
import ssl
from dataclasses import dataclass, replace
from email.message import EmailMessage
from email.utils import make_msgid, parseaddr

from app.core.config import Settings


class EmailError(Exception):
    """Gốc của mọi lỗi gửi email do module này ném ra."""


class TransientEmailError(EmailError):
    """Lỗi tạm thời, nên thử lại."""


class PermanentEmailError(EmailError):
    """Lỗi vĩnh viễn, thử lại cũng vô ích."""


@dataclass(frozen=True)
class OutgoingEmail:
    to: str
    subject: str
    text: str
    html: str


def apply_redirect(email: OutgoingEmail, redirect_to: str) -> OutgoingEmail:
    """Khi `EMAIL_REDIRECT_TO` được đặt: gửi về địa chỉ đó và ghi người nhận gốc vào tiêu đề để thử mà không làm phiền người thật."""
    if not redirect_to:
        return email
    note = f"[Thử – gốc gửi tới {email.to}] "
    return replace(
        email,
        to=redirect_to,
        subject=note + email.subject,
        text=f"(Email thử, người nhận gốc: {email.to})\n\n{email.text}",
        html=f"<p><em>Email thử, người nhận gốc: {email.to}</em></p>{email.html}",
    )


def classify_smtp_error(error: BaseException) -> type[EmailError]:
    """Quyết định một ngoại lệ khi gửi là tạm thời hay vĩnh viễn. Hàm thuần để test không cần máy chủ SMTP."""
    if isinstance(error, (smtplib.SMTPAuthenticationError, smtplib.SMTPSenderRefused, smtplib.SMTPNotSupportedError)):
        return PermanentEmailError
    if isinstance(error, smtplib.SMTPRecipientsRefused):
        codes = [code for code, _ in error.recipients.values()]
        return TransientEmailError if codes and all(400 <= code < 500 for code in codes) else PermanentEmailError
    if isinstance(error, smtplib.SMTPResponseException):
        return TransientEmailError if 400 <= error.smtp_code < 500 else PermanentEmailError
    if isinstance(error, ssl.SSLError):
        return PermanentEmailError  # lỗi bắt tay TLS thường do sai cấu hình cổng/chứng chỉ, thử lại không đổi được
    if isinstance(error, (smtplib.SMTPException, socket.timeout, TimeoutError, ConnectionError, OSError)):
        return TransientEmailError
    return PermanentEmailError


def uses_implicit_ssl(settings: Settings) -> bool:
    """Có dùng TLS ngay từ đầu kết nối (SMTPS) không: khi bật `SMTP_USE_SSL`, hoặc cổng là 465.

    Cổng 465 luôn là SMTPS; nếu vẫn thử STARTTLS (mặc định của cổng 587) thì kết nối sẽ treo đến hết timeout. Tự nhận ra để
    người cấu hình không phải nhớ đặt thêm hai biến phụ cho Gmail.
    """
    return settings.smtp_use_ssl or settings.smtp_port == 465


def _build_message(settings: Settings, email: OutgoingEmail) -> EmailMessage:
    message = EmailMessage()
    message["From"] = settings.smtp_from
    message["To"] = email.to
    message["Subject"] = email.subject
    domain = parseaddr(settings.smtp_from)[1].rpartition("@")[2] or None
    message["Message-ID"] = make_msgid(domain=domain)
    message.set_content(email.text)
    message.add_alternative(email.html, subtype="html")
    return message


def send_email(settings: Settings, email: OutgoingEmail) -> str:
    """Gửi một email và trả `Message-ID` (SMTP không trả mã của nhà cung cấp, nên dùng Message-ID tự sinh để truy vết).

    Ném `TransientEmailError` hoặc `PermanentEmailError`; không bao giờ để lọt ngoại lệ thô của smtplib/socket.
    """
    if not settings.smtp_host or not settings.smtp_from:
        raise PermanentEmailError("SMTP chưa được cấu hình (thiếu SMTP_HOST hoặc SMTP_FROM).")

    outgoing = apply_redirect(email, settings.email_redirect_to)
    message = _build_message(settings, outgoing)
    use_ssl = uses_implicit_ssl(settings)
    try:
        if use_ssl:
            client: smtplib.SMTP = smtplib.SMTP_SSL(
                settings.smtp_host, settings.smtp_port, timeout=settings.smtp_timeout_seconds
            )
        else:
            client = smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=settings.smtp_timeout_seconds)
        with client:
            if settings.smtp_starttls and not use_ssl:
                client.starttls(context=ssl.create_default_context())
            if settings.smtp_username:
                client.login(settings.smtp_username, settings.smtp_password)
            client.send_message(message)
    except EmailError:
        raise
    except Exception as exc:  # noqa: BLE001 - chủ ý gom mọi lỗi mạng/SMTP về hai loại lỗi của module
        kind = classify_smtp_error(exc)
        # Không ghi mật khẩu hay nội dung thư; chỉ loại lỗi và thông điệp ngắn từ máy chủ.
        raise kind(f"{type(exc).__name__}: {exc}") from exc
    return str(message["Message-ID"])
