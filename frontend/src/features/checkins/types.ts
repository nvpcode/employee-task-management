import type { Task } from '@/features/tasks'

export type CheckinStatus = 'not_checked_in' | 'on_time' | 'late' | 'exempt'
export type ExemptReason = 'inactive' | 'holiday' | 'not_working_day' | 'leave'

/** Trạng thái hôm nay của chính mình (khớp `TodayOut` ở backend). */
export interface Today {
  business_date: string
  timezone: string
  /** Giờ máy chủ (UTC). Chỉ dùng để đếm còn bao lâu, không dùng để quyết định đúng/trễ. */
  now: string
  deadline_at: string
  status: CheckinStatus
  exempt_reason: ExemptReason | null
  /** Chưa xác nhận và đã quá hạn theo máy chủ. */
  is_overdue: boolean
  confirmed_at: string | null
  note: string | null
  tasks: Task[]
}

export interface ConfirmResult {
  business_date: string
  status: CheckinStatus
  confirmed_at: string
  deadline_at: string
  already_confirmed: boolean
}
