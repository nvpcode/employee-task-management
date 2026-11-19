"""Test hàm thuần sinh/băm token và kiểm tra hạn."""

from datetime import datetime, timedelta, timezone

from app.features.auth.password_reset_tokens import compute_expiry, generate_reset_token, hash_reset_token, is_expired

NOW = datetime(2026, 11, 17, 2, 0, tzinfo=timezone.utc)


def test_tokens_are_unique_and_long_enough() -> None:
    first, second = generate_reset_token(), generate_reset_token()
    assert first != second
    assert len(first) >= 43  # token_urlsafe(32) ~ 43 ký tự


def test_hash_is_deterministic_hex_and_differs_from_token() -> None:
    token = generate_reset_token()
    digest = hash_reset_token(token)
    assert digest == hash_reset_token(token)
    assert digest != token
    assert len(digest) == 64 and int(digest, 16) >= 0


def test_expiry_and_is_expired_boundary() -> None:
    expires = compute_expiry(NOW, 30)
    assert expires == NOW + timedelta(minutes=30)
    assert not is_expired(expires, expires - timedelta(seconds=1))
    assert is_expired(expires, expires)  # đúng thời điểm hết hạn là đã hết
