import { apiRequest } from '@/lib/api/client'
import type { Page } from '@/types/api'

import type {
  DateRange,
  NotificationLog,
  NotificationRule,
  NotificationSummary,
  RuleUpdateInput,
  StatusFilterValue,
} from './types'

/** Nhật ký gửi theo trạng thái và khoảng ngày; phạm vi theo vai trò do backend quyết định. */
export function fetchNotifications(
  filters: { status: StatusFilterValue; range: DateRange },
  page: { page: number; limit: number },
  signal?: AbortSignal,
): Promise<Page<NotificationLog>> {
  return apiRequest<Page<NotificationLog>>('/notifications', {
    query: {
      status: filters.status,
      from_date: filters.range.from,
      to_date: filters.range.to,
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}

export function fetchNotificationSummary(range: DateRange, signal?: AbortSignal): Promise<NotificationSummary> {
  return apiRequest<NotificationSummary>('/notifications/summary', {
    query: { from_date: range.from, to_date: range.to },
    signal,
  })
}

/** Gửi lại một thông báo thất bại (ADMIN). Trả 409 nếu thông báo không còn ở trạng thái thất bại. */
export function retryNotification(id: string): Promise<NotificationLog> {
  return apiRequest<NotificationLog>(`/notifications/${id}/retry`, { method: 'POST' })
}

export function fetchRules(signal?: AbortSignal): Promise<NotificationRule[]> {
  return apiRequest<NotificationRule[]>('/notification-rules', { signal })
}

export function updateRule(code: string, input: RuleUpdateInput): Promise<NotificationRule> {
  return apiRequest<NotificationRule>(`/notification-rules/${code}`, { method: 'PATCH', body: input })
}
