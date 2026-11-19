"""Chuyển thông điệp lỗi gửi email (kỹ thuật) thành lời giải thích dễ hiểu, không lộ chi tiết nhạy cảm. Hàm thuần."""

MAX_DETAIL_LENGTH = 300

# (đoạn nhận diện trong thông điệp gốc, lời giải thích). Thứ tự quan trọng: khớp đầu tiên thắng.
_PATTERNS: tuple[tuple[str, str], ...] = (
    ("SMTP chưa được cấu hình", "Hệ thống chưa cấu hình máy chủ gửi email."),
    ("SMTPAuthenticationError", "Máy chủ email từ chối tài khoản đăng nhập của hệ thống."),
    ("SMTPRecipientsRefused", "Máy chủ email từ chối địa chỉ người nhận. Hãy kiểm tra email trong hồ sơ nhân viên."),
    ("SMTPSenderRefused", "Máy chủ email từ chối địa chỉ người gửi của hệ thống."),
    ("SSLError", "Kết nối bảo mật tới máy chủ email không thành công."),
    ("SMTPNotSupportedError", "Máy chủ email không hỗ trợ cách gửi đang cấu hình."),
    ("Timeout", "Máy chủ email không phản hồi kịp."),
    ("timed out", "Máy chủ email không phản hồi kịp."),
    ("ConnectionError", "Không kết nối được tới máy chủ email."),
    ("SMTPConnectError", "Không kết nối được tới máy chủ email."),
    ("SMTPServerDisconnected", "Máy chủ email ngắt kết nối giữa chừng."),
    ("OSError", "Không kết nối được tới máy chủ email."),
)
_EXHAUSTED_PREFIX = "Hết số lần thử"
_FALLBACK = "Gửi email không thành công."


def describe_error(status: str, last_error: str | None) -> str | None:
    """Lời giải thích cho `last_error` của một thông báo.

    Thông báo `cancelled` có lý do do chính hệ thống viết (an toàn, đã là tiếng Việt) nên giữ nguyên. Các trạng thái còn lại
    chỉ trả lời giải thích theo loại lỗi, KHÔNG chép thông điệp gốc của máy chủ (có thể chứa tên máy chủ, địa chỉ nội bộ).
    """
    if not last_error:
        return None
    if status == "cancelled":
        return last_error
    base = next((text for marker, text in _PATTERNS if marker in last_error), _FALLBACK)
    if last_error.startswith(_EXHAUSTED_PREFIX):
        return f"{base} Đã hết số lần thử lại tự động."
    return base


def truncate_detail(last_error: str | None) -> str | None:
    """Rút gọn thông điệp gốc để Admin xem khi cần; cắt để một lỗi dài bất thường không làm phình phản hồi."""
    if not last_error:
        return None
    if len(last_error) <= MAX_DETAIL_LENGTH:
        return last_error
    return last_error[: MAX_DETAIL_LENGTH - 1] + "…"
