"""Test chính sách mật khẩu (`app.core.password_policy`, docs/spec.md §3.1)."""

import pytest

from app.core.errors import AppError
from app.core.password_policy import find_password_problem, validate_password_policy


@pytest.mark.parametrize("password", ["ngan1", "123456789"])  # quá ngắn (<10)
def test_rejects_too_short(password: str) -> None:
    assert find_password_problem(password) is not None


@pytest.mark.parametrize("password", ["chiGomChuCai", "1234567890123"])
def test_requires_letters_and_digits(password: str) -> None:
    assert find_password_problem(password) is not None


def test_rejects_common_password() -> None:
    assert find_password_problem("Password123") is not None  # so khớp không phân biệt hoa thường


def test_accepts_valid_password() -> None:
    assert find_password_problem("MatKhauManh2026") is None


def test_validate_raises_app_error_with_field() -> None:
    with pytest.raises(AppError) as info:
        validate_password_policy("ngan1", field="new_password")
    assert info.value.code == "VALIDATION_ERROR"
    assert info.value.details["field"] == "new_password"
