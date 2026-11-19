import { keepPreviousData, useQuery } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { fetchAuditActions, fetchAuditLogs, fetchLoginLogs } from './api'
import type { AuditFilters, LoginFilters } from './types'

/** Nhật ký thay đổi; `enabled=false` khi bộ lọc chưa hợp lệ (ví dụ ngày bắt đầu sau ngày kết thúc). */
export function useAuditLogs(filters: AuditFilters, page: PageParams, enabled: boolean) {
  return useQuery({
    queryKey: ['audit-logs', filters, page],
    queryFn: ({ signal }) => fetchAuditLogs(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}

/** Danh sách hành động gần như không đổi trong một phiên, nên giữ lâu để khỏi tải lại mỗi lần đổi tab. */
export function useAuditActions() {
  return useQuery({
    queryKey: ['audit-actions'],
    queryFn: ({ signal }) => fetchAuditActions(signal),
    staleTime: 10 * 60 * 1000,
  })
}

export function useLoginLogs(filters: LoginFilters, page: PageParams, enabled: boolean) {
  return useQuery({
    queryKey: ['login-logs', filters, page],
    queryFn: ({ signal }) => fetchLoginLogs(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}
