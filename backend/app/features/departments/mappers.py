"""Chuyển document MongoDB của phòng ban sang schema trả ra API."""

from typing import Any

from app.features.departments.schemas import DepartmentOut
from app.shared.object_id import to_str_id


def to_department_out(doc: dict[str, Any]) -> DepartmentOut:
    """Dựng `DepartmentOut` từ document."""
    return DepartmentOut(
        id=str(doc["_id"]),
        code=doc["code"],
        name=doc["name"],
        manager_id=to_str_id(doc.get("manager_id")),
        is_active=doc["is_active"],
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )
