"""Test băm mật khẩu và token phiên (`app.core.security`)."""

from datetime import datetime, timedelta, timezone

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    password_needs_rehash,
    verify_password,
)

SECRET = "x" * 32
NOW = datetime(2026, 11, 17, 2, 0, tzinfo=timezone.utc)


def test_hash_and_verify_password() -> None:
    password_hash = hash_password("MatKhau-An-Toan-1")
    assert password_hash != "MatKhau-An-Toan-1"
    assert verify_password(password_hash, "MatKhau-An-Toan-1")
    assert not verify_password(password_hash, "sai-mat-khau-1")


def test_verify_password_rejects_garbage_hash() -> None:
    assert not verify_password("khong-phai-hash", "bat-ky-1234")


def test_fresh_hash_does_not_need_rehash() -> None:
    assert not password_needs_rehash(hash_password("MatKhau-An-Toan-1"))


def test_access_token_roundtrip() -> None:
    token = create_access_token(
        subject="abc", token_version=3, secret=SECRET, expires_minutes=60, now=datetime.now(timezone.utc)
    )
    payload = decode_access_token(token, SECRET)
    assert payload is not None
    assert payload.subject == "abc"
    assert payload.token_version == 3


def test_expired_token_is_rejected() -> None:
    # Phát hành từ rất lâu trước nên đã hết hạn so với thời điểm hiện tại.
    token = create_access_token(
        subject="abc", token_version=0, secret=SECRET, expires_minutes=1, now=NOW - timedelta(days=365)
    )
    assert decode_access_token(token, SECRET) is None


def test_token_with_wrong_secret_is_rejected() -> None:
    token = create_access_token(
        subject="abc", token_version=0, secret=SECRET, expires_minutes=60, now=datetime.now(timezone.utc)
    )
    assert decode_access_token(token, "y" * 32) is None


def test_garbage_token_is_rejected() -> None:
    assert decode_access_token("khong.phai.jwt", SECRET) is None
