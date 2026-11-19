import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { createDepartment, fetchDepartments, updateDepartment } from './api'
import type { DepartmentFilters, DepartmentUpdateInput } from './types'

/**
 * Danh sách phòng ban; giữ dữ liệu trang cũ trong lúc tải trang mới.
 * `enabled = false` cho vai trò không có quyền gọi (backend chỉ cho HR/ADMIN).
 */
export function useDepartments(filters: DepartmentFilters, page: PageParams, enabled = true) {
  return useQuery({
    queryKey: ['departments', filters, page],
    queryFn: ({ signal }) => fetchDepartments(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useCreateDepartment() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: createDepartment,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['departments'] }),
  })
}

export function useUpdateDepartment() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ id, input }: { id: string; input: DepartmentUpdateInput }) => updateDepartment(id, input),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['departments'] }),
  })
}
