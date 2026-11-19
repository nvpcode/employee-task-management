import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { createEmployee, fetchEmployees, updateEmployee } from './api'
import type { EmployeeFilters, EmployeeUpdateInput } from './types'

/**
 * Danh sách nhân viên; giữ dữ liệu trang cũ trong lúc tải trang mới để bảng không nhấp nháy.
 * `enabled = false` để vai trò không đủ quyền không gọi thừa (ví dụ bảng tên phòng ban chỉ dành cho HR/ADMIN).
 */
export function useEmployees(filters: EmployeeFilters, page: PageParams, enabled = true) {
  return useQuery({
    queryKey: ['employees', filters, page],
    queryFn: ({ signal }) => fetchEmployees(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/**
 * Hồ sơ đổi (đặc biệt vai trò, lịch, trạng thái) làm thay đổi cả trạng thái check-in của nhóm và danh sách người
 * phụ trách việc, nên làm mới cả hai thay vì chỉ danh sách nhân viên.
 */
function useRefreshAfterEmployeeChange() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: ['employees'] }),
      queryClient.invalidateQueries({ queryKey: ['checkins'] }),
    ])
}

export function useCreateEmployee() {
  const refresh = useRefreshAfterEmployeeChange()
  return useMutation({ mutationFn: createEmployee, onSuccess: refresh })
}

export function useUpdateEmployee() {
  const refresh = useRefreshAfterEmployeeChange()
  return useMutation({
    mutationFn: ({ id, input }: { id: string; input: EmployeeUpdateInput }) => updateEmployee(id, input),
    onSuccess: refresh,
  })
}
