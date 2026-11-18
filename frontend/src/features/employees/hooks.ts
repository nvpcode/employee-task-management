import { keepPreviousData, useQuery } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { fetchEmployees } from './api'
import type { EmployeeFilters } from './types'

/** Danh sách nhân viên; giữ dữ liệu trang cũ trong lúc tải trang mới để bảng không nhấp nháy. */
export function useEmployees(filters: EmployeeFilters, page: PageParams) {
  return useQuery({
    queryKey: ['employees', filters, page],
    queryFn: ({ signal }) => fetchEmployees(filters, page, signal),
    placeholderData: keepPreviousData,
  })
}
