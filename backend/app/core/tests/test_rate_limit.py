"""Test rate limit bằng Redis giả trong bộ nhớ (không cần Redis thật), trên app tối giản dùng đúng dependency của auth."""

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings, get_settings
from app.core.errors import register_exception_handlers
from app.core.rate_limit import get_rate_limit_store
from app.features.auth.rate_limits import login_email_limit, login_ip_limit


class FakeRedis:
    """Chỉ cài `incr/expire/ttl` như limiter cần; thời gian do test điều khiển bằng `advance`."""

    def __init__(self) -> None:
        self.now = 0.0
        self.values: dict[str, int] = {}
        self.expires_at: dict[str, float] = {}

    def _purge(self, name: str) -> None:
        if name in self.expires_at and self.expires_at[name] <= self.now:
            self.values.pop(name, None)
            self.expires_at.pop(name, None)

    async def incr(self, name: str) -> int:
        self._purge(name)
        self.values[name] = self.values.get(name, 0) + 1
        return self.values[name]

    async def expire(self, name: str, time: int) -> bool:
        self.expires_at[name] = self.now + time
        return True

    async def ttl(self, name: str) -> int:
        self._purge(name)
        if name not in self.values:
            return -2
        if name not in self.expires_at:
            return -1
        return int(self.expires_at[name] - self.now)

    def advance(self, seconds: float) -> None:
        self.now += seconds


class BrokenRedis:
    """Mô phỏng Redis không kết nối được."""

    async def incr(self, name: str) -> int:
        raise ConnectionError("Redis down")

    async def expire(self, name: str, time: int) -> bool:
        raise ConnectionError("Redis down")

    async def ttl(self, name: str) -> int:
        raise ConnectionError("Redis down")


def make_client(store: object, **overrides: int | bool) -> TestClient:
    settings = Settings(jwt_secret="x" * 32, _env_file=None, **overrides)
    app = FastAPI()
    register_exception_handlers(app)
    app.dependency_overrides[get_settings] = lambda: settings
    app.dependency_overrides[get_rate_limit_store] = lambda: store

    @app.post("/login", dependencies=[Depends(login_ip_limit), Depends(login_email_limit)])
    async def login() -> dict[str, bool]:
        return {"ok": True}

    return TestClient(app)


def post(client: TestClient, email: str = "a@x.vn"):
    """Gửi đăng nhập; mọi request từ TestClient có cùng IP ("testclient"), nên IP là chiều cố định, email là chiều thay đổi."""
    return client.post("/login", json={"email": email, "password": "p"})


@pytest.fixture
def redis() -> FakeRedis:
    return FakeRedis()


def test_email_over_limit_returns_429_with_retry_after(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_email_max=3, rate_limit_login_email_window_seconds=300)
    assert [post(client).status_code for _ in range(3)] == [200, 200, 200]
    response = post(client)
    assert response.status_code == 429
    assert response.json()["code"] == "RATE_LIMITED"
    assert int(response.headers["Retry-After"]) == 300
    assert "a@x.vn" not in response.text  # không phản chiếu email, không lộ tài khoản


def test_window_expiry_reopens(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_email_max=1, rate_limit_login_email_window_seconds=60)
    assert post(client).status_code == 200
    assert post(client).status_code == 429
    redis.advance(61)
    assert post(client).status_code == 200


def test_blocked_attempts_do_not_extend_window(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_email_max=1, rate_limit_login_email_window_seconds=60)
    post(client)
    redis.advance(30)
    response = post(client)
    assert response.status_code == 429
    assert int(response.headers["Retry-After"]) == 30  # còn 30 giây, không bị gia hạn thành 60


def test_email_key_is_case_insensitive_and_independent_per_email(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_email_max=1)
    assert post(client, "a@x.vn").status_code == 200
    assert post(client, "A@X.vn").status_code == 429  # cùng email khác hoa/thường
    assert post(client, "b@x.vn").status_code == 200  # email khác không bị ảnh hưởng


def test_ip_limit_is_independent_from_email_limit(redis: FakeRedis) -> None:
    # Hạn mức IP nhỏ, hạn mức email lớn: nhiều email khác nhau từ cùng một IP vẫn bị chặn theo IP.
    client = make_client(redis, rate_limit_login_ip_max=2, rate_limit_login_email_max=100)
    assert post(client, "a@x.vn").status_code == 200
    assert post(client, "b@x.vn").status_code == 200
    assert post(client, "c@x.vn").status_code == 429


def test_email_limit_applies_even_when_ip_limit_is_loose(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_ip_max=100, rate_limit_login_email_max=1)
    assert post(client, "a@x.vn").status_code == 200
    assert post(client, "a@x.vn").status_code == 429


def test_redis_down_fails_open() -> None:
    client = make_client(BrokenRedis(), rate_limit_login_email_max=1, rate_limit_login_ip_max=1)
    assert [post(client).status_code for _ in range(5)] == [200] * 5


def test_disabled_flag_skips_limiter(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_enabled=False, rate_limit_login_email_max=1, rate_limit_login_ip_max=1)
    assert [post(client).status_code for _ in range(3)] == [200] * 3
    assert redis.values == {}


def test_malformed_body_is_not_counted_per_email(redis: FakeRedis) -> None:
    client = make_client(redis, rate_limit_login_email_max=1)
    for _ in range(3):
        assert client.post("/login", content=b"khong-phai-json").status_code == 200  # không có khóa email để đếm
    assert not any(k.startswith("ratelimit:login_email:") for k in redis.values)
