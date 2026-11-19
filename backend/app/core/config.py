"""Cấu hình ứng dụng, đọc từ biến môi trường hoặc file `.env` (xem docs/spec.md §9.1).

Mọi bí mật (JWT, SMTP...) chỉ lấy từ môi trường, không hardcode và không commit.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Toàn bộ cấu hình runtime của backend; tên field khớp tên biến môi trường (không phân biệt hoa thường)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "development"
    app_timezone: str = "Asia/Ho_Chi_Minh"  # múi giờ nghiệp vụ, dùng cho mọi quy tắc ngày/giờ
    checkin_deadline: str = "09:00"  # hạn xác nhận mặc định (HH:MM); dùng khi chưa có lịch làm việc mặc định trong DB
    default_workdays: str = "1,2,3,4,5"  # ngày làm việc mặc định theo ISO (1=Thứ Hai ... 7=Chủ Nhật); Thứ Hai–Thứ Sáu

    # Chính sách nghỉ phép (spec §3.6): HR đổi qua biến môi trường, không viết cứng trong code.
    leave_sick_backdate_days: int = 3  # nghỉ ốm được xin bù cho tối đa số ngày đã qua này; loại khác không được xin ngày đã qua

    # Lịch nhắc (spec §9.1). Chỉ dùng làm giá trị khởi tạo cho `notification_rules` (script seed); sau đó DB là nguồn sự thật
    # nên đổi giờ nhắc trong DB không bị ghi đè khi seed lại.
    reminder_1_time: str = "09:05"
    reminder_2_enabled: bool = True
    reminder_2_time: str = "09:30"
    escalation_enabled: bool = False
    escalation_time: str = "10:00"

    # Gửi email (spec §9). Bí mật chỉ nằm trong môi trường. `smtp_host` rỗng nghĩa là chưa cấu hình: thông báo bị đánh dấu failed.
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from: str = ""
    smtp_starttls: bool = True  # cổng 587: nâng cấp TLS sau khi kết nối
    smtp_use_ssl: bool = False  # cổng 465: TLS ngay từ đầu (không dùng chung với starttls)
    smtp_timeout_seconds: int = 15
    # Khi đặt, MỌI email bị chuyển tới địa chỉ này (kèm ghi chú người nhận gốc) để thử hệ thống mà không gửi cho người thật.
    email_redirect_to: str = ""

    # Gửi lại và chạy bù (spec §9.2). Chạy bù: Beat bỏ lỡ lịch thì vẫn nhắc nếu chưa quá bấy nhiêu phút kể từ giờ nhắc.
    notification_max_attempts: int = 3
    notification_retry_base_seconds: int = 60  # lần thử lại thứ n chờ base * 5^(n-1) giây (60, 300, ...)
    notification_catchup_minutes: int = 60

    mongodb_uri: str = "mongodb://mongo:27017"
    mongodb_db: str = "employee_task_management"
    redis_url: str = "redis://redis:6379/0"

    frontend_base_url: str = "http://localhost:5173"  # origin duy nhất được CORS cho phép

    # Phiên đăng nhập (spec §3.1)
    jwt_secret: str = Field(min_length=32)  # bắt buộc, tối thiểu 32 ký tự; không có giá trị mặc định
    jwt_expire_minutes: int = 480  # thời hạn phiên (phút)
    cookie_secure: bool = False  # production phải bật (chỉ gửi cookie qua HTTPS)

    # Khóa tài khoản khi đăng nhập sai liên tiếp (spec §3.1)
    login_max_failed_attempts: int = 5
    login_lock_minutes: int = 15

    # Rate limit bằng Redis, cửa sổ cố định (spec §11.1). Redis lỗi thì cho qua (fail-open, xem core/rate_limit.py).
    # Hạn mức theo IP đặt rộng vì cả văn phòng có thể dùng chung một IP (NAT) và cùng đăng nhập quanh 09:00.
    rate_limit_enabled: bool = True
    rate_limit_login_ip_max: int = 60
    rate_limit_login_ip_window_seconds: int = 60
    rate_limit_login_email_max: int = 10  # theo email, chặn dò mật khẩu một tài khoản từ nhiều IP
    rate_limit_login_email_window_seconds: int = 300
    rate_limit_change_password_max: int = 5  # theo tài khoản đang đăng nhập (không có phiên thì theo IP)
    rate_limit_change_password_window_seconds: int = 300

    # Quên mật khẩu qua email: hạn token và giới hạn tần suất (không đăng nhập nên theo IP và theo email băm).
    password_reset_expire_minutes: int = 30
    rate_limit_forgot_ip_max: int = 10
    rate_limit_forgot_ip_window_seconds: int = 300
    rate_limit_forgot_email_max: int = 3  # chặn dội thư vào hộp thư một người
    rate_limit_forgot_email_window_seconds: int = 900
    rate_limit_reset_ip_max: int = 10  # chặn dò token
    rate_limit_reset_ip_window_seconds: int = 300
    # Kiểm tra liên kết khi mở trang đặt lại: bộ đếm riêng để việc mở/tải lại trang không ăn vào lượt gửi mật khẩu mới,
    # nhưng vẫn chặn dò token (mỗi lần gọi là một lần đoán). Rộng hơn `reset` một chút vì mỗi lần mở trang gọi một lần.
    rate_limit_reset_verify_ip_max: int = 20
    rate_limit_reset_verify_ip_window_seconds: int = 300

    # Dữ liệu khởi tạo bởi `python -m app.cli.seed` (spec §13.2)
    seed_admin_email: str | None = None
    seed_admin_password: str | None = None
    seed_admin_name: str = "Quản trị hệ thống"
    seed_sample_holidays: bool = False  # true: seed thêm ngày lễ cố định theo dương lịch (HR vẫn phải rà soát lại)


@lru_cache
def get_settings() -> Settings:
    """Trả về Settings dùng chung (khởi tạo một lần); test có thể gọi `get_settings.cache_clear()`."""
    return Settings()
