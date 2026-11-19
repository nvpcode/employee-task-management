import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type { Employee, EmployeeCreateInput, EmployeeFilters, EmployeeUpdateInput } from './types'

/** Danh sách nhân viên theo bộ lọc + phân trang; phạm vi dữ liệu do backend quyết định theo vai trò. */
export function fetchEmployees(
  filters: EmployeeFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<Page<Employee>> {
  return apiRequest<Page<Employee>>('/employees', {
    query: { q: filters.q.trim(), status: filters.status, page: page.page, limit: page.limit },
    signal,
  })
}

/** Tạo nhân viên (HR/ADMIN). `password` là mật khẩu tạm; backend bắt buộc nhân viên đổi ở lần đăng nhập đầu. */
export function createEmployee(input: EmployeeCreateInput): Promise<Employee> {
  return apiRequest<Employee>('/employees', { method: 'POST', body: input })
}

/** Cập nhật một phần: chỉ gửi các trường đã đổi (trường bỏ qua = giữ nguyên, `null` = xóa giá trị tùy chọn). */
export function updateEmployee(id: string, input: EmployeeUpdateInput): Promise<Employee> {
  return apiRequest<Employee>(`/employees/${id}`, { method: 'PATCH', body: input })
}
