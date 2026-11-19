"""Tác vụ Celery của thông báo nhắc (docs/spec.md §9.2).

Hai tác vụ:
  - `notifications.tick`: Beat gọi mỗi phút; lập thông báo đến giờ rồi đưa từng thông báo vào hàng đợi gửi.
  - `notifications.send`: gửi một thông báo; lỗi tạm thời thì đặt lịch thử lại với backoff, có giới hạn số lần.
"""

import asyncio
import logging

from bson import ObjectId
from celery import Task

from app.core.time import utcnow
from app.features.notifications.factory import build_sender, collect_pending
from app.features.notifications.sender import DeliveryResult, Outcome
from app.workers.celery_app import celery_app
from app.workers.runtime import open_database

logger = logging.getLogger(__name__)


async def _tick() -> list[str]:
    async with open_database() as (db, settings):
        return [str(log_id) for log_id in await collect_pending(db, settings, utcnow())]


async def _deliver(log_id: str) -> DeliveryResult:
    async with open_database() as (db, settings):
        return await build_sender(db, settings).deliver(ObjectId(log_id), utcnow())


@celery_app.task(name="notifications.tick")
def tick() -> int:
    """Lập thông báo đến giờ và đưa vào hàng đợi gửi. Trả số thông báo được đưa vào hàng đợi."""
    log_ids = asyncio.run(_tick())
    for log_id in log_ids:
        send_notification.delay(log_id)
    if log_ids:
        logger.info("Đưa %s thông báo vào hàng đợi gửi", len(log_ids))
    return len(log_ids)


@celery_app.task(bind=True, name="notifications.send")
def send_notification(self: Task, log_id: str) -> str:
    """Gửi một thông báo. Lỗi tạm thời: thử lại sau `retry_in_seconds` (số lần tối đa do dịch vụ gửi quyết định)."""
    result = asyncio.run(_deliver(log_id))
    if result.outcome == Outcome.RETRY and result.retry_in_seconds is not None:
        # `max_retries=None`: giới hạn thật nằm ở `attempts` trong DB (NOTIFICATION_MAX_ATTEMPTS), không phải bộ đếm của Celery.
        raise self.retry(countdown=result.retry_in_seconds, max_retries=None)
    return result.outcome.value
