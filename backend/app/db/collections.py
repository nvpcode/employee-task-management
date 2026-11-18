"""Tên các collection MongoDB (docs/spec.md §7.1), gom một chỗ để tránh gõ sai chuỗi rải rác."""

EMPLOYEES = "employees"  # gộp tài khoản đăng nhập và hồ sơ nhân viên (quyết định v1.1)
DEPARTMENTS = "departments"
WORK_SCHEDULES = "work_schedules"
HOLIDAYS = "holidays"
LEAVE_REQUESTS = "leave_requests"
TASKS = "tasks"
DAILY_CHECKINS = "daily_checkins"  # chỉ chứa bản ghi đã xác nhận (on_time/late); trạng thái khác được suy ra khi truy vấn
LOGIN_LOGS = "login_logs"
AUDIT_LOGS = "audit_logs"
