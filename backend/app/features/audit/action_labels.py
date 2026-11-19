"""Danh mục hành động audit kèm nhãn tiếng Việt, để giao diện dựng ô lọc mà không phải hard-code mã.

Mã hành động lấy thẳng từ `actions.py` (nguồn duy nhất); file này chỉ thêm nhãn. Hành động mới thêm vào `actions.py`
mà chưa có nhãn vẫn hiện (nhãn tạm = chính mã) thay vì biến mất khỏi ô lọc; test nhắc bổ sung nhãn.
"""

from app.features.audit import actions

ACTION_LABELS: dict[str, str] = {
    actions.EMPLOYEE_CREATE: "Tạo nhân viên",
    actions.EMPLOYEE_UPDATE: "Cập nhật nhân viên (gồm đổi quyền, vô hiệu hóa)",
    actions.DEPARTMENT_CREATE: "Tạo phòng ban",
    actions.DEPARTMENT_UPDATE: "Cập nhật phòng ban",
    actions.PASSWORD_CHANGE: "Đổi mật khẩu",
    actions.PASSWORD_RESET: "Đặt lại mật khẩu qua email",
    actions.SCHEDULE_CREATE: "Tạo lịch làm việc",
    actions.SCHEDULE_UPDATE: "Cập nhật lịch làm việc",
    actions.HOLIDAY_CREATE: "Thêm ngày nghỉ lễ",
    actions.HOLIDAY_DELETE: "Xóa ngày nghỉ lễ",
    actions.LEAVE_CREATE: "Tạo đơn nghỉ",
    actions.LEAVE_APPROVE: "Duyệt đơn nghỉ",
    actions.LEAVE_REJECT: "Từ chối đơn nghỉ",
    actions.LEAVE_CANCEL: "Hủy đơn nghỉ",
    actions.NOTIFICATION_RULE_UPDATE: "Đổi quy tắc nhắc email",
    actions.NOTIFICATION_RETRY: "Gửi lại email thất bại",
    actions.TASK_CREATE: "Tạo công việc",
    actions.TASK_UPDATE: "Sửa công việc",
}


def declared_action_codes() -> list[str]:
    """Mọi mã hành động khai báo trong `actions.py` (hằng chuỗi viết hoa), theo thứ tự khai báo."""
    return [value for name, value in vars(actions).items() if name.isupper() and isinstance(value, str)]


def list_action_options() -> list[tuple[str, str]]:
    """Danh sách `(mã, nhãn)`; mã chưa có nhãn dùng chính mã làm nhãn."""
    return [(code, ACTION_LABELS.get(code, code)) for code in declared_action_codes()]
