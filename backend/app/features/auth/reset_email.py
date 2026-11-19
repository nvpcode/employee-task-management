"""Email đặt lại mật khẩu: dựng nội dung (hàm thuần) và gửi nền, giọng văn theo `notifications/templates.py`.

Quy tắc: lỗi gửi chỉ ghi log mức ERROR (không lộ ra phản hồi, không ghi token); mọi giá trị chèn vào HTML đều escape.
Chiều phụ thuộc: auth được import `notifications.mailer/templates`, không ngược lại.
"""

import asyncio
import logging
from collections.abc import Awaitable, Callable
from html import escape
from urllib.parse import quote

from app.core.config import Settings
from app.features.auth.password_reset_service import PendingReset
from app.features.notifications.mailer import OutgoingEmail, send_email
from app.features.notifications.templates import NO_REPLY, SIGNATURE

logger = logging.getLogger(__name__)

RESET_SUBJECT = "[Hệ thống công việc] Đặt lại mật khẩu"

ResetEmailSender = Callable[[Settings, PendingReset], Awaitable[None]]


def build_reset_link(frontend_base_url: str, token: str) -> str:
    """Liên kết tới trang đặt lại mật khẩu của frontend, kèm token trong query string."""
    return f"{frontend_base_url.rstrip('/')}/reset-password?token={quote(token, safe='')}"


def build_reset_email(pending: PendingReset, link: str, expire_minutes: int) -> OutgoingEmail:
    """Nội dung email: liên kết, hạn dùng, lời dặn bỏ qua nếu không yêu cầu. Không bao giờ chứa mật khẩu."""
    greeting = f"Chào {pending.full_name}," if pending.full_name else "Xin chào,"
    lines = [
        greeting,
        "Chúng tôi nhận được yêu cầu đặt lại mật khẩu cho tài khoản của bạn.",
        f"Liên kết bên dưới có hiệu lực trong {expire_minutes} phút và chỉ dùng được một lần.",
        "Nếu bạn không yêu cầu, hãy bỏ qua email này; mật khẩu của bạn sẽ không thay đổi.",
    ]
    text = "\n\n".join(lines) + f"\n\nĐặt lại mật khẩu tại: {link}\n\n{SIGNATURE}\n{NO_REPLY}\n"

    safe_link = escape(link, quote=True)
    body = "".join(f"<p>{escape(line)}</p>" for line in lines)
    html = (
        '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:15px;line-height:1.55;color:#16302d">'
        f"{body}"
        f'<p><a href="{safe_link}" style="display:inline-block;background:#1d5f57;color:#ffffff;'
        'padding:10px 16px;border-radius:6px;text-decoration:none">Đặt lại mật khẩu</a></p>'
        '<p style="font-size:13px;color:#4b5d5a">Nếu nút không hiển thị, mở đường dẫn: '
        f'<a href="{safe_link}" style="color:#1d5f57">{escape(link)}</a></p>'
        f"<p>{escape(SIGNATURE)}<br>"
        f'<span style="font-size:13px;color:#4b5d5a">{escape(NO_REPLY)}</span></p></div>'
    )
    return OutgoingEmail(to=pending.email, subject=RESET_SUBJECT, text=text, html=html)


async def deliver_reset_email(settings: Settings, pending: PendingReset) -> None:
    """Gửi email trong tác vụ nền. Nuốt mọi lỗi (chỉ log ERROR) vì phản hồi HTTP đã trả và không được lộ kết quả gửi."""
    link = build_reset_link(settings.frontend_base_url, pending.token)
    email = build_reset_email(pending, link, settings.password_reset_expire_minutes)
    try:
        await asyncio.to_thread(send_email, settings, email)
    except Exception as exc:  # noqa: BLE001 - tác vụ nền không được làm sập; lỗi chỉ để vận hành xem log
        # Chỉ ghi id nhân viên và loại lỗi; không ghi token/liên kết/nội dung thư.
        logger.error("Gửi email đặt lại mật khẩu thất bại (nhân viên %s): %s", pending.employee_id, type(exc).__name__)
