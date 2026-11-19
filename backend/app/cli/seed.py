"""Khởi tạo dữ liệu nền (docs/spec.md §13.2). Chạy: `python -m app.cli.seed`.

Idempotent: chạy lại nhiều lần không tạo trùng. Gồm:
  1. Tài khoản ADMIN đầu tiên (từ `SEED_ADMIN_EMAIL` / `SEED_ADMIN_PASSWORD`; buộc đổi mật khẩu ở lần đăng nhập đầu).
  2. Lịch làm việc mặc định (từ `APP_TIMEZONE`, `CHECKIN_DEADLINE`, `DEFAULT_WORKDAYS`) nếu chưa có lịch mặc định nào.
  3. Bộ quy tắc nhắc mặc định (`notification_rules`) từ cấu hình môi trường; thiếu quy tắc nào thì thêm quy tắc đó, không ghi đè
     quy tắc đã có (Admin có thể đã chỉnh giờ).
  4. Ngày lễ mẫu CỐ ĐỊNH THEO DƯƠNG LỊCH, chỉ khi bật `SEED_SAMPLE_HOLIDAYS=true`. Không seed Tết hay ngày nghỉ bù vì thay đổi theo
     năm; HR phải tự rà soát và khai báo ngày lễ chính thức.
"""

import asyncio
import logging
import sys
from datetime import date

from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.business_time import parse_hhmm, to_business_date
from app.core.config import Settings, get_settings
from app.core.logging import configure_logging
from app.core.password_policy import find_password_problem
from app.core.roles import Role
from app.core.security import hash_password
from app.core.time import utcnow
from app.db.client import create_client
from app.db.indexes import ensure_indexes
from app.features.employees.factory import new_employee_document
from app.features.employees.repository import EmployeeRepository
from app.features.holidays.repository import HolidayRepository
from app.features.holidays.schemas import SCOPE_COMPANY
from app.features.notifications.defaults import default_rules
from app.features.notifications.rules_repository import NotificationRuleRepository
from app.features.schedules.repository import ScheduleRepository

logger = logging.getLogger(__name__)

ADMIN_EMPLOYEE_CODE = "ADMIN001"
DEFAULT_SCHEDULE_NAME = "Hành chính"

# Ngày lễ cố định theo dương lịch: (tháng, ngày, tên).
_FIXED_HOLIDAYS = [
    (1, 1, "Tết Dương lịch"),
    (4, 30, "Ngày Giải phóng miền Nam"),
    (5, 1, "Ngày Quốc tế Lao động"),
    (9, 2, "Quốc khánh"),
]


async def _seed_admin(db: AsyncDatabase, settings: Settings) -> bool:
    """Tạo ADMIN nếu chưa có. Trả False khi cấu hình sai hoặc xung đột mã nhân viên."""
    email = (settings.seed_admin_email or "").strip().lower()
    password = settings.seed_admin_password or ""
    if not email or not password:
        logger.error("Thiếu SEED_ADMIN_EMAIL hoặc SEED_ADMIN_PASSWORD trong môi trường.")
        return False
    problem = find_password_problem(password)
    if problem is not None:
        logger.error("SEED_ADMIN_PASSWORD không đạt chính sách: %s", problem)
        return False

    employees = EmployeeRepository(db)
    if await employees.get_by_email(email) is not None:
        logger.info("Tài khoản %s đã tồn tại, bỏ qua.", email)
        return True

    document = new_employee_document(
        employee_code=ADMIN_EMPLOYEE_CODE,
        full_name=settings.seed_admin_name,
        email=email,
        password_hash=await asyncio.to_thread(hash_password, password),
        role=Role.ADMIN,
        now=utcnow(),
    )
    try:
        await employees.insert(document)
    except DuplicateKeyError:
        logger.error("Mã nhân viên %s đã được dùng bởi tài khoản khác.", ADMIN_EMPLOYEE_CODE)
        return False
    logger.info("Đã tạo ADMIN %s (buộc đổi mật khẩu ở lần đăng nhập đầu).", email)
    return True


async def _seed_default_schedule(db: AsyncDatabase, settings: Settings) -> None:
    """Tạo lịch làm việc mặc định từ cấu hình nếu chưa có lịch mặc định nào."""
    schedules = ScheduleRepository(db)
    if await schedules.get_default() is not None:
        logger.info("Đã có lịch làm việc mặc định, bỏ qua.")
        return
    now = utcnow()
    await schedules.insert(
        {
            "name": DEFAULT_SCHEDULE_NAME,
            "weekdays": sorted({int(part) for part in settings.default_workdays.split(",") if part.strip()}),
            "timezone": settings.app_timezone,
            "checkin_deadline": parse_hhmm(settings.checkin_deadline).strftime("%H:%M"),
            "is_default": True,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
    )
    logger.info("Đã tạo lịch làm việc mặc định '%s'.", DEFAULT_SCHEDULE_NAME)


async def _seed_notification_rules(db: AsyncDatabase, settings: Settings) -> None:
    """Thêm các quy tắc nhắc mặc định còn thiếu. Giờ nhắc từ biến môi trường chỉ có tác dụng ở lần tạo đầu tiên."""
    rules = NotificationRuleRepository(db)
    created = 0
    for rule in default_rules(settings):
        now = utcnow()
        if await rules.insert_if_missing({**rule, "created_at": now, "updated_at": now}):
            created += 1
    logger.info("Quy tắc nhắc mặc định: thêm %s, đã có sẵn %s.", created, len(default_rules(settings)) - created)


async def _seed_sample_holidays(db: AsyncDatabase, settings: Settings) -> None:
    """Thêm các ngày lễ cố định theo dương lịch của năm hiện tại (theo múi giờ công ty); bỏ qua ngày đã có."""
    holidays = HolidayRepository(db)
    year = to_business_date(utcnow(), settings.app_timezone).year
    created = 0
    for month, day, name in _FIXED_HOLIDAYS:
        try:
            await holidays.insert(
                {"date": date(year, month, day).isoformat(), "name": name, "scope": SCOPE_COMPANY, "created_at": utcnow()}
            )
            created += 1
        except DuplicateKeyError:
            continue
    logger.info("Ngày lễ mẫu năm %s: thêm %s, đã có sẵn %s.", year, created, len(_FIXED_HOLIDAYS) - created)


async def run_seed() -> int:
    """Chạy toàn bộ bước seed. Trả mã thoát: 0 thành công, 1 cấu hình sai."""
    settings = get_settings()
    client = create_client(settings)
    try:
        db = client[settings.mongodb_db]
        await ensure_indexes(db)
        if not await _seed_admin(db, settings):
            return 1
        await _seed_default_schedule(db, settings)
        await _seed_notification_rules(db, settings)
        if settings.seed_sample_holidays:
            await _seed_sample_holidays(db, settings)
        return 0
    finally:
        await client.close()


def main() -> None:
    configure_logging()
    sys.exit(asyncio.run(run_seed()))


if __name__ == "__main__":
    main()
