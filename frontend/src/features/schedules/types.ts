/** Lịch làm việc trả từ API (khớp `ScheduleOut`); `checkin_deadline` dạng `HH:MM` theo `timezone`. */
export interface Schedule {
  id: string
  name: string
  /** Thứ trong tuần theo ISO: 1 = Thứ Hai ... 7 = Chủ Nhật, đã sắp tăng dần. */
  weekdays: number[]
  timezone: string
  checkin_deadline: string
  is_active: boolean
  is_default: boolean
  created_at: string
  updated_at: string
}

/** Dữ liệu tạo lịch (khớp `ScheduleCreate`). */
export interface ScheduleCreateInput {
  name: string
  weekdays: number[]
  timezone: string
  checkin_deadline: string
  is_default: boolean
}

/** Cập nhật một phần (khớp `ScheduleUpdate`): chỉ trường được gửi mới đổi. */
export type ScheduleUpdateInput = Partial<ScheduleCreateInput & { is_active: boolean }>
