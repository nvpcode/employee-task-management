/** Trạng thái thật của một thông báo trong nhật ký gửi (khớp `LogStatus` ở backend). */
export type LogStatus = 'pending' | 'sending' | 'retrying' | 'sent' | 'cancelled' | 'failed'

/** Giá trị lọc trạng thái: `waiting` gom ba trạng thái chưa xong (chờ, đang gửi, chờ thử lại); chuỗi rỗng là tất cả. */
export type StatusFilterValue = '' | 'sent' | 'failed' | 'cancelled' | 'waiting'

export interface PersonRef {
  id: string
  /** Null khi hồ sơ không còn. */
  name: string | null
}

/** Một dòng nhật ký gửi (khớp `NotificationOut`). */
export interface NotificationLog {
  id: string
  rule_code: string
  rule_label: string
  level: number
  /** Ngày nghiệp vụ được nhắc, `YYYY-MM-DD`. */
  business_date: string
  status: LogStatus
  recipient_id: string
  recipient_name: string | null
  recipient_email: string
  /** Những người được nhắc tới trong thư (rút gọn); `employee_count` là tổng số thật. */
  employees: PersonRef[]
  employee_count: number
  attempts: number
  /** Lý do lỗi/hủy dạng dễ hiểu, đã lọc thông tin kỹ thuật. */
  error_message: string | null
  /** Thông điệp lỗi gốc rút gọn; chỉ ADMIN nhận được. */
  technical_detail: string | null
  sent_at: string | null
  provider_message_id: string | null
  next_retry_at: string | null
  created_at: string
  updated_at: string
  /** Thông báo đang thất bại và người dùng là ADMIN. */
  can_retry: boolean
}

/** Đếm theo trạng thái cho một khoảng ngày (khớp `NotificationSummaryOut`). */
export interface NotificationSummary {
  total: number
  sent: number
  failed: number
  cancelled: number
  /** Chờ gửi + đang gửi + chờ thử lại. */
  waiting: number
  /** Thất bại hẳn, cần Admin xử lý. */
  needs_manual: number
}

export interface DateRange {
  from: string
  to: string
}

/**
 * Phản hồi của thao tác "Gửi lại" gắn với đúng dòng vừa bấm (thay cho thông báo chung ở đầu danh sách, nơi người
 * dùng ở dòng thứ 15 không nhìn thấy).
 */
export type RetryFeedback = { kind: 'queued'; recipient: string } | { kind: 'error'; message: string }

/** Quy tắc nhắc (khớp `RuleOut`). */
export interface NotificationRule {
  code: string
  label: string
  description: string
  enabled: boolean
  /** `HH:MM` theo múi giờ lịch của từng nhân viên. */
  time: string
  level: number
  recipient_policy: 'employee' | 'manager'
  updated_at: string | null
}

/** Chỉ `enabled` và `time` được đổi. */
export interface RuleUpdateInput {
  enabled?: boolean
  time?: string
}
