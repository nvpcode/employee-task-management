/** Kiểu dữ liệu của màn nhật ký hệ thống (khớp `backend/app/features/audit/read_schemas.py`). */

/** Một dòng nhật ký thay đổi; `changes` dạng `{trường: {from?, to?}}`, trường nhạy cảm đã bị máy chủ che thành `***`. */
export interface AuditLog {
  id: string
  created_at: string
  actor_id: string | null
  actor_name: string | null
  action: string
  action_label: string
  resource: string
  resource_id: string | null
  resource_name: string | null
  changes: Record<string, unknown>
}

/** Một lựa chọn trong ô lọc hành động. */
export interface ActionOption {
  code: string
  label: string
}

/** Bộ lọc nhật ký thay đổi; ngày là `YYYY-MM-DD` theo giờ nghiệp vụ. */
export interface AuditFilters {
  action: string
  resource: string
  actorId: string
  from: string
  to: string
}

/** Mã lý do một lần đăng nhập thất bại/thành công. */
export type LoginReason = 'ok' | 'unknown_email' | 'inactive' | 'bad_password' | 'locked'

export interface LoginLog {
  id: string
  logged_in_at: string
  email: string
  user_id: string | null
  user_name: string | null
  success: boolean
  reason: string
  ip: string | null
  user_agent: string | null
}

/** Bộ lọc nhật ký đăng nhập; `result` rỗng nghĩa là cả thành công lẫn thất bại. */
export interface LoginFilters {
  email: string
  result: '' | 'success' | 'failed'
  from: string
  to: string
}
