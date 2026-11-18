import { keepPreviousData, useQuery } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { fetchDepartments } from './api'
import type { DepartmentFilters } from './types'

/** Danh sách phòng ban; giữ dữ liệu trang cũ trong lúc tải trang mới. */
export function useDepartments(filters: DepartmentFilters, page: PageParams) {
  return useQuery({
    queryKey: ['departments', filters, page],
    queryFn: ({ signal }) => fetchDepartments(filters, page, signal),
    placeholderData: keepPreviousData,
  })
}
