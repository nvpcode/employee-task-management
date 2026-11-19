import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type { Department, DepartmentCreateInput, DepartmentFilters, DepartmentUpdateInput } from './types'

/** Danh sách phòng ban theo bộ lọc + phân trang. */
export function fetchDepartments(
  filters: DepartmentFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<Page<Department>> {
  return apiRequest<Page<Department>>('/departments', {
    query: { q: filters.q.trim(), page: page.page, limit: page.limit },
    signal,
  })
}

/** Tạo phòng ban; backend tự viết hoa mã và kiểm tra trùng mã. */
export function createDepartment(input: DepartmentCreateInput): Promise<Department> {
  return apiRequest<Department>('/departments', { method: 'POST', body: input })
}

/** Cập nhật một phần; lưu trữ = `is_active: false` (bị chặn nếu còn nhân viên đang làm việc). */
export function updateDepartment(id: string, input: DepartmentUpdateInput): Promise<Department> {
  return apiRequest<Department>(`/departments/${id}`, { method: 'PATCH', body: input })
}
