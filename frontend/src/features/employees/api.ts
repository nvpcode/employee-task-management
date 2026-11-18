import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type { Employee, EmployeeFilters } from './types'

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
