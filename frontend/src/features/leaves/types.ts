export type DayPart = 'full' | 'morning' | 'afternoon'
export type LeaveType = 'annual' | 'sick' | 'unpaid' | 'other'
export type LeaveStatus = 'pending' | 'approved' | 'rejected' | 'cancelled'

/** Đơn nghỉ phép trả từ API (khớp `LeaveOut`); ngày dạng `YYYY-MM-DD`. */
export interface Leave {
  id: string
  employee_id: string
  employee_name: string | null
  from_date: string
  to_date: string
  day_part: DayPart
  type: LeaveType
  reason: string | null
  status: LeaveStatus
  decided_by: string | null
  decided_by_name: string | null
  decided_at: string | null
  decision_note: string | null
  cancelled_by_name: string | null
  cancelled_at: string | null
  cancel_note: string | null
  /** Toàn bộ khoảng nghỉ đã qua (đơn chờ duyệt mà đã qua cần xử lý gấp). */
  is_past: boolean
  created_at: string
  updated_at: string
}

export interface LeaveInput {
  from_date: string
  to_date: string
  day_part: DayPart
  type: LeaveType
  reason: string | null
}

export interface LeavePreview {
  /** Số ngày làm việc thực sự bị trừ; nghỉ nửa ngày tính 0,5. */
  working_days: number
  skipped: Array<{ date: string; reason: 'not_working_day' | 'holiday' }>
}
