"""Quản lý nhân viên (docs/spec.md §3.2).

Cố ý KHÔNG import `router` ở đây: `auth.deps` cần `employees.repository`, còn `employees.router` cần `auth.deps`;
import router trong `__init__` sẽ tạo vòng. `api/v1/router.py` import thẳng `employees.router`.
"""
