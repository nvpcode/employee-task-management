"""Test mẫu email: chủ đề theo mức nhắc, escape HTML, nội dung không lộ dữ liệu thừa."""

from app.features.notifications.templates import Member, format_date, render_employee_reminder, render_manager_digest

LINK = "http://localhost:8080/"


def test_format_date_is_vietnamese_style() -> None:
    assert format_date("2026-11-17") == "17/11/2026"


def test_first_reminder_subject_matches_spec() -> None:
    mail = render_employee_reminder("Lan", "2026-11-17", "09:00", 1, LINK)
    assert mail.subject == "[Daily Task] Bạn chưa xác nhận công việc ngày 17/11/2026"
    assert "trước 09:00 ngày 17/11/2026" in mail.text
    assert LINK in mail.text and LINK in mail.html


def test_reminder_says_it_is_still_possible_to_confirm_late() -> None:
    mail = render_employee_reminder("Lan", "2026-11-17", "09:00", 1, LINK)
    assert "vẫn có thể xác nhận" in mail.text and "trễ" in mail.text


def test_html_shows_plain_link_and_no_reply_notice() -> None:
    mail = render_employee_reminder("Lan", "2026-11-17", "09:00", 1, LINK)
    assert f">{LINK}</a>" in mail.html  # đường dẫn dạng chữ, không chỉ nằm trong nút
    assert "vui lòng không trả lời" in mail.html and "vui lòng không trả lời" in mail.text


def test_second_reminder_says_which_round() -> None:
    mail = render_employee_reminder("Lan", "2026-11-17", "09:00", 2, LINK)
    assert "Nhắc lần 2" in mail.subject


def test_html_escapes_untrusted_names() -> None:
    mail = render_employee_reminder("<script>alert(1)</script>", "2026-11-17", "09:00", 1, LINK)
    assert "<script>" not in mail.html
    assert "&lt;script&gt;" in mail.html


def test_manager_digest_lists_each_member_and_counts_them() -> None:
    members = [Member("EMP002", "Lan"), Member("EMP003", "Hùng")]
    mail = render_manager_digest("Quản Lý", "2026-11-17", members, LINK)
    assert mail.subject == "[Daily Task] 2 người trong nhóm chưa xác nhận công việc ngày 17/11/2026"
    assert "- Lan (EMP002)" in mail.text and "- Hùng (EMP003)" in mail.text
    assert "<li>Hùng (EMP003)</li>" in mail.html


def test_digest_html_escapes_member_names() -> None:
    mail = render_manager_digest("Q", "2026-11-17", [Member("E1", "<b>x</b>")], LINK)
    assert "<b>x</b>" not in mail.html
