"""Test dựng bộ lọc danh sách nhân viên (`queries.py`)."""

from bson import ObjectId

from app.features.employees.queries import build_employee_query


def test_empty_filters_give_empty_query() -> None:
    assert build_employee_query() == {}


def test_combines_filters_with_and() -> None:
    department_id, manager_id = ObjectId(), ObjectId()
    query = build_employee_query(department_id=department_id, manager_id=manager_id, status="active")
    assert query == {"department_id": department_id, "manager_id": manager_id, "status": "active"}


def test_text_search_escapes_regex_characters() -> None:
    query = build_employee_query(text="a.b(c)")
    patterns = {clause[field]["$regex"] for clause in query["$or"] for field in clause}
    assert patterns == {r"a\.b\(c\)"}  # ký tự đặc biệt bị escape, không bị hiểu là regex


def test_blank_text_is_ignored() -> None:
    assert build_employee_query(text="   ") == {}
