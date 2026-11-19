import type { Page } from '@/types/api'

/** Trạng thái check-in; khớp `CheckinStatus` ở backend. */
export type CheckinStatus = 'not_checked_in' | 'on_time' | 'late' | 'exempt'
export type ExemptReason = 'inactive' | 'holiday' | 'not_working_day' | 'leave'
export type TaskStatus = 'todo' | 'in_progress' | 'blocked' | 'done' | 'cancelled'

/** Tổng hợp theo trạng thái (khớp `StatusSummary`). Đếm theo lượt-ngày: mỗi nhân viên mỗi ngày là một lượt. */
export interface StatusSummary {
  total: number
  not_checked_in: number
  on_time: number
  late: number
  exempt: number
  /** Số lượt có nghĩa vụ xác nhận = total - exempt. */
  required: number
  /** on_time / required; null khi không ai có nghĩa vụ. */
  on_time_rate: number | null
}

export interface DaySummary {
  business_date: string
  summary: StatusSummary
  /** Phần của `summary.not_checked_in` đã quá hạn trong ngày đó. */
  overdue_not_checked_in: number
}

/** Một dòng (nhân viên, ngày) cần chú ý. */
export interface CheckinRow {
  employee_id: string
  employee_code: string
  full_name: string
  department_id: string | null
  department_name: string | null
  business_date: string
  status: CheckinStatus
  exempt_reason: ExemptReason | null
  is_overdue: boolean
  confirmed_at: string | null
  deadline_at: string
}

/** Khớp `CheckinSummaryOut` ở backend. */
export interface CheckinSummary {
  from_date: string
  /** Ngày kết thúc thực tế: ngày tương lai không được tính nên có thể sớm hơn ngày đã chọn. */
  to_date: string
  active_employees: number
  summary: StatusSummary
  /** Phần của `summary.not_checked_in` đã quá hạn; phần còn lại vẫn còn hạn (trạng thái bình thường). */
  overdue_not_checked_in: number
  days: DaySummary[]
  items: CheckinRow[]
  items_total: number
  items_truncated: boolean
}

export interface TaskCounts {
  todo: number
  in_progress: number
  blocked: number
  done: number
  cancelled: number
  total: number
  /** Tập con của các việc còn phải làm; không cộng thêm vào `total`. */
  overdue: number
}

export interface TaskGroupRow {
  key: string | null
  name: string
  counts: TaskCounts
}

/** Khớp `TaskSummaryOut` ở backend. */
export interface TaskSummary {
  business_date: string
  totals: TaskCounts
  by_department: TaskGroupRow[]
  by_assignee: TaskGroupRow[]
}

/** Phòng ban rút gọn cho ô chọn (chỉ HR/ADMIN gọi được danh sách phòng ban). */
export interface DepartmentOption {
  id: string
  name: string
}

export type DepartmentOptions = Page<DepartmentOption>

export interface DashboardFilters {
  /** `YYYY-MM-DD`. */
  from: string
  to: string
  /** Rỗng = tất cả phòng ban trong phạm vi quyền. */
  departmentId: string
  /** Rỗng = danh sách mặc định (chưa xác nhận và trễ). */
  status: CheckinStatus | ''
}
