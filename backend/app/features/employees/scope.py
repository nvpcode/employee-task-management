"""Phạm vi nhân viên mà người gọi được xem (docs/spec.md §8.2): dùng chung cho nghỉ phép, task, check-in.

Phạm vi MVP một cấp: HR/ADMIN toàn công ty; MANAGER mình và nhân viên báo cáo trực tiếp; EMPLOYEE chỉ mình.
"""

from bson import ObjectId

from app.core.principal import AuthUser
from app.core.roles import HR_ROLES, Role
from app.features.employees.repository import EmployeeRepository


async def visible_employee_ids(actor: AuthUser, employees: EmployeeRepository) -> list[ObjectId] | None:
    """Id nhân viên người gọi được xem: `None` = toàn công ty (HR/ADMIN), còn lại là danh sách giới hạn."""
    if actor.role in HR_ROLES:
        return None
    own_id = ObjectId(actor.id)
    if actor.role == Role.MANAGER:
        return [own_id, *await employees.find_ids_by_manager(own_id)]
    return [own_id]


async def team_employee_ids(actor: AuthUser, employees: EmployeeRepository) -> list[ObjectId] | None:
    """Id nhân viên của các màn theo dõi "nhóm": `None` = toàn công ty (HR/ADMIN).

    Khác `visible_employee_ids`: MANAGER chỉ gồm nhân viên báo cáo trực tiếp, KHÔNG gồm chính quản lý. Màn nhóm
    (Tổng quan, Nhóm hôm nay, báo cáo check-in) cần số liệu khớp với danh sách người quản lý phải theo dõi; quản lý tự
    xem trạng thái của mình ở màn "Hôm nay". Giữ hàm riêng để đơn nghỉ phép/task/nhật ký (cần "mình + nhóm") không đổi.
    EMPLOYEE giữ như `visible_employee_ids` (chỉ mình) vì không có nhóm để theo dõi.
    """
    if actor.role in HR_ROLES:
        return None
    own_id = ObjectId(actor.id)
    if actor.role == Role.MANAGER:
        return await employees.find_ids_by_manager(own_id)
    return [own_id]
