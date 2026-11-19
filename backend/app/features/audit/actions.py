"""Danh sách hành động bắt buộc ghi audit log (docs/spec.md §11.1). Thêm hằng mới ở đây khi có hành động mới."""

EMPLOYEE_CREATE = "employee.create"
EMPLOYEE_UPDATE = "employee.update"  # gồm đổi quyền và vô hiệu hóa (xem trường `changes`)
DEPARTMENT_CREATE = "department.create"
DEPARTMENT_UPDATE = "department.update"
PASSWORD_CHANGE = "auth.password_change"
PASSWORD_RESET = "auth.password_reset"

SCHEDULE_CREATE = "schedule.create"
SCHEDULE_UPDATE = "schedule.update"
HOLIDAY_CREATE = "holiday.create"
HOLIDAY_DELETE = "holiday.delete"

LEAVE_CREATE = "leave.create"
LEAVE_APPROVE = "leave.approve"
LEAVE_REJECT = "leave.reject"
LEAVE_CANCEL = "leave.cancel"

NOTIFICATION_RULE_UPDATE = "notification_rule.update"  # Admin bật/tắt hoặc đổi giờ một quy tắc nhắc (spec §11.1: log cấu hình email)
NOTIFICATION_RETRY = "notification.retry"  # Admin đặt lại một thông báo thất bại để gửi lại

TASK_CREATE = "task.create"
TASK_UPDATE = "task.update"  # chỉ khi sửa nội dung/giao lại; cập nhật tiến độ (trạng thái, tick checklist) không ghi audit
