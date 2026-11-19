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

export interface TeamStatusItem {
  employee_id: string
  employee_code: string
  full_name: string
  department_id: string | null
  status: CheckinStatus
  exempt_reason: ExemptReason | null
  is_overdue: boolean
  confirmed_at: string | null
  deadline_at: string
}

/** Tổng hợp theo trạng thái, tính trên cả nhóm (không phụ thuộc bộ lọc trạng thái đang chọn). */
export interface StatusSummary {
  total: number
  not_checked_in: number
  on_time: number
  late: number
  exempt: number
  /** Số người có nghĩa vụ xác nhận = total - exempt. */
  required: number
  on_time_rate: number | null
}

export interface TeamStatus {
  business_date: string
  summary: StatusSummary
  items: TeamStatusItem[]
  page: number
  limit: number
  total: number
}

export interface TeamFilters {
  /** `YYYY-MM-DD`; rỗng = hôm nay. */
  date: string
  status: CheckinStatus | ''
  q: string
}

/** Một mục checklist tại thời điểm xác nhận (khớp `SnapshotChecklistItem` ở backend). */
export interface SnapshotChecklistItem {
  title: string
  done: boolean
}

/** Task tại thời điểm xác nhận; không đổi khi task bị sửa về sau. `status`/`priority` là chuỗi thô của backend. */
export interface SnapshotTask {
  task_id: string
  title: string
  status: string
  priority: string
  due_date: string | null
  checklist: SnapshotChecklistItem[]
}

/** Một lần xác nhận trong lịch sử (khớp `CheckinOut`). Chỉ có `on_time`/`late` vì ngày khác không có bản ghi. */
export interface CheckinRecord {
  id: string
  employee_id: string
  employee_name: string | null
  /** `YYYY-MM-DD`. */
  business_date: string
  status: CheckinStatus
  confirmed_at: string
  deadline_at: string
  note: string | null
  tasks: SnapshotTask[]
}

export interface HistoryFilters {
  /** `YYYY-MM-DD`. */
  from: string
  to: string
  /** Rỗng = toàn bộ phạm vi quyền của người xem. */
  employeeId: string
}
