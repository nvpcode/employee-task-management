import { apiRequest } from '@/lib/api/client'

import type { Page, PageParams } from '@/types/api'

import type { CheckinRecord, ConfirmResult, HistoryFilters, TeamFilters, TeamStatus, Today } from './types'

/** Trạng thái check-in hôm nay của chính mình, hạn xác nhận và các task đang có hiệu lực. */
export function fetchToday(signal?: AbortSignal): Promise<Today> {
  return apiRequest<Today>('/daily-checkins/today', { signal })
}

/** Xác nhận kế hoạch hôm nay. Server lấy nhân viên từ phiên đăng nhập và tự quyết định đúng giờ/trễ. */
export function confirmCheckin(note: string | null): Promise<ConfirmResult> {
  return apiRequest<ConfirmResult>('/daily-checkins/confirm', { method: 'POST', body: { note } })
}

/** Trạng thái xác nhận cả nhóm theo ngày; phạm vi (nhóm của quản lý hay toàn công ty) do backend quyết định theo vai trò. */
export function fetchTeamStatus(
  filters: TeamFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<TeamStatus> {
  return apiRequest<TeamStatus>('/daily-checkins/team-status', {
    query: {
      business_date: filters.date,
      status: filters.status,
      q: filters.q.trim(),
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}

/** Lịch sử xác nhận, mới nhất trước. Chỉ có ngày đã xác nhận; phạm vi người xem do backend quyết định theo vai trò. */
export function fetchHistory(
  filters: HistoryFilters,
  page: PageParams,
  signal?: AbortSignal,
): Promise<Page<CheckinRecord>> {
  return apiRequest<Page<CheckinRecord>>('/daily-checkins/history', {
    query: {
      from_date: filters.from,
      to_date: filters.to,
      employee_id: filters.employeeId,
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}
