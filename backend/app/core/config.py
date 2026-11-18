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

    mongodb_uri: str ="mongodb://mongo:27017"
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

    # Dữ liệu khởi tạo bởi `python -m app.cli.seed` (spec §13.2)
    seed_admin_email: str | None = None
    seed_admin_password: str | None = None
    seed_admin_name: str = "Quản trị hệ thống"
    seed_sample_holidays: bool = False  # true: seed thêm ngày lễ cố định theo dương lịch (HR vẫn phải rà soát lại)


@lru_cache
def get_settings() -> Settings:
    """Trả về Settings dùng chung (khởi tạo một lần); test có thể gọi `get_settings.cache_clear()`."""
    return Settings()
