"""Dựng planner và sender từ database + cấu hình. Dùng cho tiến trình Celery (không có FastAPI để tiêm phụ thuộc)."""

from datetime import datetime, timedelta

from bson import ObjectId
from pymongo.asynchronous.database import AsyncDatabase

from app.core.config import Settings
from app.features.checkins.repository import CheckinRepository
from app.features.checkins.status_resolver import StatusResolver
from app.features.employees.repository import EmployeeRepository
from app.features.holidays.repository import HolidayRepository
from app.features.leaves.repository import LeaveRepository
from app.features.notifications.logs_repository import NotificationLogRepository
from app.features.notifications.mailer import send_email
from app.features.notifications.planner import ReminderPlanner
from app.features.notifications.rules_repository import NotificationRuleRepository
from app.features.notifications.sender import STALE_LOCK, NotificationSender
from app.features.schedules.effective import ScheduleResolver
from app.features.schedules.repository import ScheduleRepository

_STUCK_GRACE = timedelta(minutes=2)  # thông báo tạo ra hơn 2 phút mà chưa ai gửi thì coi là bị bỏ quên


def _status_resolver(db: AsyncDatabase, settings: Settings) -> StatusResolver:
    return StatusResolver(
        CheckinRepository(db), LeaveRepository(db), HolidayRepository(db), ScheduleResolver(ScheduleRepository(db), settings)
    )


def build_planner(db: AsyncDatabase, settings: Settings) -> ReminderPlanner:
    return ReminderPlanner(
        NotificationRuleRepository(db),
        NotificationLogRepository(db),
        EmployeeRepository(db),
        ScheduleResolver(ScheduleRepository(db), settings),
        _status_resolver(db, settings),
        settings,
    )


def build_sender(db: AsyncDatabase, settings: Settings) -> NotificationSender:
    return NotificationSender(
        NotificationLogRepository(db),
        EmployeeRepository(db),
        _status_resolver(db, settings),
        lambda email: send_email(settings, email),
        settings,
    )


async def collect_pending(db: AsyncDatabase, settings: Settings, now: datetime) -> list[ObjectId]:
    """Một lượt của Beat: lập kế hoạch các thông báo đến giờ, cộng thêm những thông báo bị bỏ quên cần đưa lại vào hàng đợi.

    Trả danh sách `_id` cần gửi (không trùng). Gửi lại thông báo bị bỏ quên an toàn vì worker nhận bằng `claim` nguyên tử.
    """
    created = await build_planner(db, settings).plan(now)
    stuck = await NotificationLogRepository(db).find_stuck(now, _STUCK_GRACE, STALE_LOCK)
    return list(dict.fromkeys([*created, *stuck]))
