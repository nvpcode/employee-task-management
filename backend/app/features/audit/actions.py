"""Danh sách hành động bắt buộc ghi audit log (docs/spec.md §11.1). Thêm hằng mới ở đây khi có hành động mới."""

EMPLOYEE_CREATE = "employee.create"
EMPLOYEE_UPDATE = "employee.update"  # gồm đổi quyền và vô hiệu hóa (xem trường `changes`)
DEPARTMENT_CREATE = "department.create"
DEPARTMENT_UPDATE = "department.update"
PASSWORD_CHANGE = "auth.password_change"
