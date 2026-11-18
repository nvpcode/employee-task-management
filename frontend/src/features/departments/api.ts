import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type { Department, DepartmentFilters } from './types'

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
