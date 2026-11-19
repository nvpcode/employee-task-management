import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type { ActionOption, AuditFilters, AuditLog, LoginFilters, LoginLog } from './types'

/** Nhật ký thay đổi dữ liệu, mới nhất trước (chỉ ADMIN; vai trò khác nhận 403). */
export function fetchAuditLogs(
  filters: AuditFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<Page<AuditLog>> {
  return apiRequest<Page<AuditLog>>('/audit-logs', {
    query: {
      action: filters.action,
      resource: filters.resource,
      actor_id: filters.actorId,
      from_date: filters.from,
      to_date: filters.to,
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}

/** Mã hành động kèm nhãn tiếng Việt để dựng ô lọc. */
export function fetchAuditActions(signal?: AbortSignal): Promise<ActionOption[]> {
  return apiRequest<ActionOption[]>('/audit-logs/actions', { signal })
}

/** Nhật ký đăng nhập, mới nhất trước. */
export function fetchLoginLogs(
  filters: LoginFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<Page<LoginLog>> {
  return apiRequest<Page<LoginLog>>('/login-logs', {
    query: {
      email: filters.email.trim(),
      success: filters.result === '' ? undefined : filters.result === 'success',
      from_date: filters.from,
      to_date: filters.to,
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}
