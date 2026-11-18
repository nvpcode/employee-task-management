import { apiRequest } from '@/lib/api/client'

import type { ConfirmResult, Today } from './types'

/** Trạng thái check-in hôm nay của chính mình, hạn xác nhận và các task đang có hiệu lực. */
export function fetchToday(signal?: AbortSignal): Promise<Today> {
  return apiRequest<Today>('/daily-checkins/today', { signal })
}

/** Xác nhận kế hoạch hôm nay. Server lấy nhân viên từ phiên đăng nhập và tự quyết định đúng giờ/trễ. */
export function confirmCheckin(note: string | null): Promise<ConfirmResult> {
  return apiRequest<ConfirmResult>('/daily-checkins/confirm', { method: 'POST', body: { note } })
}
