"""Test schema nhân viên: chuẩn hóa email và chặn `null` ở trường bắt buộc khi cập nhật."""

import pytest
from pydantic import ValidationError

from app.features.employees.schemas import EmployeeCreate, EmployeeUpdate


def test_email_is_lowercased_on_create() -> None:
    data = EmployeeCreate(employee_code="E1", full_name="An", email="An.Nguyen@Example.COM", password="x")
    assert data.email == "an.nguyen@example.com"


def test_invalid_object_id_is_rejected() -> None:
    with pytest.raises(ValidationError):
        EmployeeCreate(employee_code="E1", full_name="An", email="a@example.com", password="x", department_id="zzz")


def test_update_allows_omitting_fields() -> None:
    assert EmployeeUpdate().model_dump(exclude_unset=True) == {}


@pytest.mark.parametrize("field", ["full_name", "email", "role", "status"])
def test_update_rejects_explicit_null_for_required_fields(field: str) -> None:
    with pytest.raises(ValidationError):
        EmployeeUpdate(**{field: None})


def test_update_allows_clearing_optional_references() -> None:
    update = EmployeeUpdate(department_id=None, manager_id=None)
    assert update.model_dump(exclude_unset=True) == {"department_id": None, "manager_id": None}
