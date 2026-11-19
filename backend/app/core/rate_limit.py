"""Giới hạn tần suất (rate limit) dùng Redis, cửa sổ cố định (docs/spec.md §11.1).

Khác với khóa tài khoản (`features/auth`, đếm sai mật khẩu theo tài khoản), limiter này chặn theo tần suất
yêu cầu, nên ngăn được cả việc dò nhiều tài khoản từ một IP lẫn việc đập liên tục vào một endpoint.

Dùng lại cho endpoint nhạy cảm khác: khai báo một dependency bằng `rate_limit(...)` rồi gắn vào route.

    limit_x = rate_limit("x", key_fn=ip_key, limit=lambda s: s.rate_limit_x_max, window=lambda s: s.rate_limit_x_window_seconds)
    @router.post("/x", dependencies=[Depends(limit_x)])

QUYẾT ĐỊNH FAIL-OPEN (có chủ đích): nếu Redis không kết nối được hoặc trả lỗi, ghi log cảnh báo và CHO QUA.
Lý do: rate limit là lớp phòng thủ bổ sung; để sự cố hạ tầng Redis khóa mọi người đăng nhập (kể cả lúc 09:00
khi cả công ty check-in) là thiệt hại lớn hơn rủi ro dò mật khẩu trong lúc Redis tạm hỏng, vốn vẫn còn khóa
tài khoản và Argon2 chống đỡ. Đổi lại, cần theo dõi log cảnh báo "rate limit" để biết Redis có đang hỏng.

IP client: dùng `request.client.host`. Uvicorn (`--proxy-headers`) đã thay giá trị này bằng IP thật lấy từ
`X-Forwarded-For` nhưng CHỈ khi proxy nằm trong `FORWARDED_ALLOW_IPS`; vì vậy KHÔNG đọc header này thủ công ở
đây (client tự gửi header giả được). Nginx phải ghi đè `X-Forwarded-For` bằng `$remote_addr` (xem infra/nginx).
"""

import hashlib
import logging
from collections.abc import Awaitable, Callable
from functools import lru_cache
from typing import Annotated, Protocol

from fastapi import Depends, Request

from app.core.config import Settings, get_settings
from app.core.errors import rate_limited

logger = logging.getLogger(__name__)

KeyFn = Callable[[Request, Settings], Awaitable[str | None]]
"""Trả về khóa đếm (đã hash/không chứa dữ liệu nhạy cảm), hoặc None nếu không xác định được thì bỏ qua limiter."""


class RateLimitStore(Protocol):
    """Phần tối thiểu của client Redis mà limiter cần; test thay bằng bản giả trong bộ nhớ."""

    async def incr(self, name: str) -> int: ...

    async def expire(self, name: str, time: int) -> object: ...

    async def ttl(self, name: str) -> int: ...


@lru_cache
def get_rate_limit_store() -> RateLimitStore:
    """Client Redis dùng chung. Kết nối lười (chưa nối cho tới lần gọi đầu); timeout ngắn để Redis treo không làm chậm đăng nhập."""
    from redis.asyncio import from_url  # import trễ: test không cần cài/kết nối Redis

    return from_url(get_settings().redis_url, socket_connect_timeout=1, socket_timeout=1)


async def check_limit(store: RateLimitStore, key: str, limit: int, window_seconds: int) -> int:
    """Đếm một lượt vào `key`; trả 0 nếu còn trong hạn mức, ngược lại trả số giây phải chờ (>= 1).

    Cửa sổ cố định: khóa Redis có TTL = cửa sổ, đặt ở lượt đầu tiên. Lượt bị chặn vẫn được đếm nhưng không
    gia hạn TTL nên không thể "khóa mãi" bằng cách cứ gửi tiếp.
    """
    count = await store.incr(key)
    if count == 1:
        await store.expire(key, window_seconds)
    if count <= limit:
        return 0
    remaining = await store.ttl(key)
    if remaining < 0:
        # Khóa mất TTL (tiến trình chết giữa INCR và EXPIRE): đặt lại để không bị chặn vĩnh viễn.
        await store.expire(key, window_seconds)
        remaining = window_seconds
    return max(remaining, 1)


def rate_limit(
    scope: str,
    key_fn: KeyFn,
    limit: Callable[[Settings], int],
    window: Callable[[Settings], int],
) -> Callable[..., Awaitable[None]]:
    """Tạo dependency giới hạn `limit` lượt trong `window` giây cho mỗi khóa do `key_fn` trả về.

    `limit`/`window` nhận Settings thay vì số cố định để đọc cấu hình lúc chạy (không đọc env khi import).
    Vượt hạn mức: ném `rate_limited` (HTTP 429 + `Retry-After`).
    """

    async def dependency(
        request: Request,
        settings: Annotated[Settings, Depends(get_settings)],
        store: Annotated[RateLimitStore, Depends(get_rate_limit_store)],
    ) -> None:
        if not settings.rate_limit_enabled:
            return
        key_part = await key_fn(request, settings)
        if key_part is None:
            return
        try:
            retry_after = await check_limit(store, f"ratelimit:{scope}:{key_part}", limit(settings), window(settings))
        except Exception:  # noqa: BLE001 - fail-open có chủ đích, xem docstring module
            logger.warning("Rate limit '%s' bị bỏ qua vì Redis lỗi (fail-open)", scope, exc_info=True)
            return
        if retry_after:
            logger.warning("Rate limit '%s' vượt ngưỡng, chặn %s giây", scope, retry_after)
            raise rate_limited(retry_after)

    return dependency


async def ip_key(request: Request, settings: Settings) -> str | None:
    """Khóa theo IP client (đã được uvicorn xử lý theo `--proxy-headers`, không đọc header thủ công)."""
    return request.client.host if request.client else None


def hash_key(value: str) -> str:
    """Băm giá trị định danh (email...) để không lưu thông tin cá nhân dạng rõ trong Redis."""
    return hashlib.sha256(value.strip().lower().encode()).hexdigest()[:32]
