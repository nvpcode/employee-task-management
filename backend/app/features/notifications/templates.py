"""Nội dung email nhắc (docs/spec.md §9.3). Hàm thuần: nhận dữ kiện, trả chủ đề + nội dung văn bản + HTML.

Nội dung cố ý chỉ có tên, ngày, hạn và liên kết; không đưa dữ liệu nhân sự nhạy cảm vào email (docs/spec.md §3.7).
Mọi giá trị chèn vào HTML đều được escape.
"""

from dataclasses import dataclass
from datetime import date
from html import escape


@dataclass(frozen=True)
class RenderedEmail:
    subject: str
    text: str
    html: str


@dataclass(frozen=True)
class Member:
    """Một nhân viên trong thư tổng hợp gửi quản lý."""

    employee_code: str
    full_name: str


def format_date(business_date: str) -> str:
    """`2026-11-17` → `17/11/2026`."""
    return date.fromisoformat(business_date).strftime("%d/%m/%Y")


SIGNATURE = "— Hệ thống quản lý công việc nội bộ"
NO_REPLY = "Email gửi tự động, vui lòng không trả lời."


def _text_footer(link: str, link_label: str) -> str:
    return f"\n\n{link_label}: {link}\n\n{SIGNATURE}\n{NO_REPLY}\n"


def _wrap_html(paragraphs: list[str], link: str, button_text: str) -> str:
    """Khung HTML chung. Đường dẫn dạng chữ đặt dưới nút vì một số hộp thư công ty chặn/ẩn nút."""
    body = "".join(f"<p>{paragraph}</p>" for paragraph in paragraphs)
    safe_link = escape(link, quote=True)
    return (
        '<div style="font-family:Segoe UI,Arial,sans-serif;font-size:15px;line-height:1.55;color:#16302d">'
        f"{body}"
        f'<p><a href="{safe_link}" style="display:inline-block;background:#1d5f57;color:#ffffff;'
        f'padding:10px 16px;border-radius:6px;text-decoration:none">{escape(button_text)}</a></p>'
        f'<p style="font-size:13px;color:#4b5d5a">Nếu nút không hiển thị, mở đường dẫn: '
        f'<a href="{safe_link}" style="color:#1d5f57">{escape(link)}</a></p>'
        f"<p>{escape(SIGNATURE)}<br>"
        f'<span style="font-size:13px;color:#4b5d5a">{escape(NO_REPLY)}</span></p></div>'
    )


def render_employee_reminder(
    full_name: str, business_date: str, deadline_text: str, level: int, link: str
) -> RenderedEmail:
    """Email nhắc nhân viên chưa xác nhận. `level` 1 là nhắc đầu; từ 2 trở lên ghi rõ "nhắc lần N"."""
    date_text = format_date(business_date)
    prefix = "[Daily Task] " if level <= 1 else f"[Daily Task] Nhắc lần {level}: "
    subject = f"{prefix}Bạn chưa xác nhận công việc ngày {date_text}"
    lines = [
        f"Chào {full_name},",
        f"Hệ thống chưa ghi nhận xác nhận kế hoạch công việc của bạn trước {deadline_text} ngày {date_text}.",
        # Khớp câu chữ của màn "Hôm nay": quá hạn vẫn xác nhận được, để người nhận lúc 09:05 không bỏ qua vì tưởng đã muộn.
        "Bạn vẫn có thể xác nhận ngay bây giờ; lần xác nhận này sẽ được ghi nhận là trễ.",
        "Nếu bạn đang nghỉ phép hoặc không có lịch làm việc, vui lòng liên hệ HR/Quản lý để cập nhật.",
    ]
    text = "\n\n".join(lines) + _text_footer(link, "Xác nhận tại")
    html = _wrap_html([escape(line) for line in lines], link, "Xác nhận kế hoạch hôm nay")
    return RenderedEmail(subject, text, html)


def render_manager_digest(manager_name: str, business_date: str, members: list[Member], link: str) -> RenderedEmail:
    """Thư tổng hợp gửi quản lý: những người trong nhóm vẫn chưa xác nhận."""
    date_text = format_date(business_date)
    subject = f"[Daily Task] {len(members)} người trong nhóm chưa xác nhận công việc ngày {date_text}"
    intro = f"Chào {manager_name},"
    detail = f"Những người sau trong nhóm của bạn vẫn chưa xác nhận kế hoạch công việc ngày {date_text}:"
    names = [f"{member.full_name} ({member.employee_code})" for member in members]
    text = f"{intro}\n\n{detail}\n" + "\n".join(f"- {name}" for name in names) + _text_footer(link, "Xem chi tiết")
    items = "".join(f"<li>{escape(name)}</li>" for name in names)
    html = _wrap_html([escape(intro), f"{escape(detail)}</p><ul>{items}</ul><p>"], link, "Xem trạng thái nhóm")
    return RenderedEmail(subject, text, html)
