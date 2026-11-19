import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { fetchNotificationSummary, fetchNotifications, fetchRules, retryNotification, updateRule } from './api'
import type { DateRange, RuleUpdateInput, StatusFilterValue } from './types'

/** Nhật ký gửi; giữ dữ liệu cũ khi đổi bộ lọc/trang để danh sách không nhấp nháy. `enabled` tắt khi khoảng ngày chưa hợp lệ. */
export function useNotifications(
  filters: { status: StatusFilterValue; range: DateRange },
  page: { page: number; limit: number },
  enabled: boolean,
) {
  return useQuery({
    queryKey: ['notifications', 'list', filters, page],
    queryFn: ({ signal }) => fetchNotifications(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}

export function useNotificationSummary(range: DateRange, enabled: boolean) {
  return useQuery({
    queryKey: ['notifications', 'summary', range],
    queryFn: ({ signal }) => fetchNotificationSummary(range, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/** Gửi lại: làm mới cả danh sách lẫn số đếm. Làm mới cả khi lỗi 409 vì khi đó trạng thái hiển thị đã cũ. */
export function useRetryNotification() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: retryNotification,
    onSettled: () => queryClient.invalidateQueries({ queryKey: ['notifications'] }),
  })
}

export function useRules() {
  return useQuery({ queryKey: ['notification-rules'], queryFn: ({ signal }) => fetchRules(signal) })
}

export function useUpdateRule(code: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (input: RuleUpdateInput) => updateRule(code, input),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['notification-rules'] }),
  })
}
