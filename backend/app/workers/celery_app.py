"""Ứng dụng Celery: broker Redis, lịch Beat chạy mỗi phút (docs/spec.md §9.2).

Chạy (xem docker-compose.yml):
  celery -A app.workers.celery_app worker -l info
  celery -A app.workers.celery_app beat -l info
"""

from celery import Celery

from app.core.config import get_settings
from app.core.logging import configure_logging

configure_logging()
_settings = get_settings()

celery_app = Celery("edtms", broker=_settings.redis_url, include=["app.workers.tasks"])

celery_app.conf.update(
    # Mọi mốc giờ nghiệp vụ tính trong code theo múi giờ lịch của từng nhân viên; Celery chỉ cần đồng hồ UTC ổn định.
    timezone="UTC",
    enable_utc=True,
    # Nhận tin nhắn muộn (sau khi làm xong) và trả lại hàng đợi nếu worker chết: không mất thông báo (TC15).
    # An toàn vì việc gửi nhận thông báo bằng `claim` nguyên tử nên chạy lặp không gây gửi trùng.
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
    task_time_limit=120,  # một lần gửi không được treo quá 2 phút (SMTP có timeout riêng, ngắn hơn)
    broker_connection_retry_on_startup=True,
    beat_schedule={
        "notifications-tick": {
            "task": "notifications.tick",
            "schedule": 60.0,  # mỗi phút: xem quy tắc nào đến giờ (chống trùng bằng khóa, nên chạy lặp vô hại)
        },
    },
)
