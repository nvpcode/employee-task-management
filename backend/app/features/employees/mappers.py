"""Chuyển document MongoDB của nhân viên sang schema trả ra API."""

from typing import Any

from app.features.employees.schemas import EmployeeOut
from app.shared.object_id import to_str_id


def to_employee_out(doc: dict[str, Any]) -> EmployeeOut:
    """Dựng `EmployeeOut` từ document; cố ý chỉ chọn các trường công khai để không lộ hash/trạng thái khóa."""
    return EmployeeOut(
        id=str(doc["_id"]),
        employee_code=doc["employee_code"],
        full_name=doc["full_name"],
        email=doc["email"],
        role=doc["role"],
        department_id=to_str_id(doc.get("department_id")),
        manager_id=to_str_id(doc.get("manager_id")),
        schedule_id=to_str_id(doc.get("schedule_id")),
        position=doc.get("position"),
        hire_date=doc.get("hire_date"),
        status=doc["status"],
        must_change_password=doc.get("must_change_password", False),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
