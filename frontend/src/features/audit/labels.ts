import { BUSINESS_TIMEZONE } from '@/lib/business-date'

/** Loại đối tượng bị tác động (khớp `resource` backend ghi vào audit). */
export const RESOURCE_LABELS: Record<string, string> = {
  employee: 'Nhân viên',
  department: 'Phòng ban',
  schedule: 'Lịch làm việc',
  holiday: 'Ngày nghỉ lễ',
  leave: 'Đơn nghỉ',
  task: 'Công việc',
}

/** Tên trường trong `changes` hiển thị cho người đọc; trường lạ hiện nguyên tên. */
const FIELD_LABELS: Record<string, string> = {
  employee_code: 'Mã nhân viên',
  full_name: 'Họ tên',
  email: 'Email',
  role: 'Vai trò',
  status: 'Trạng thái',
  department_id: 'Phòng ban',
  manager_id: 'Quản lý trực tiếp',
  schedule_id: 'Lịch làm việc',
  position: 'Chức danh',
  hire_date: 'Ngày vào làm',
  code: 'Mã',
  name: 'Tên',
  checkin_deadline: 'Hạn xác nhận',
  is_default: 'Lịch mặc định',
  date: 'Ngày',
  employee_id: 'Nhân viên',
  from_date: 'Từ ngày',
  to_date: 'Đến ngày',
  day_part: 'Phần ngày nghỉ',
  backdated: 'Tạo cho ngày đã qua',
  title: 'Tiêu đề',
  assignee_ids: 'Người được giao',
  checklist: 'Số mục checklist',
}

export function fieldLabel(field: string): string {
  return FIELD_LABELS[field] ?? field
}

export function resourceLabel(resource: string): string {
  return RESOURCE_LABELS[resource] ?? resource
}

/** Lý do đăng nhập thất bại/thành công, nói cho người quản trị (khác thông báo chung chung cho người dùng). */
const LOGIN_REASON_LABELS: Record<string, string> = {
  ok: 'Đăng nhập thành công',
  unknown_email: 'Email không tồn tại',
  inactive: 'Tài khoản đã bị vô hiệu hóa',
  bad_password: 'Sai mật khẩu',
  locked: 'Tài khoản đang bị khóa tạm',
}

export function loginReasonLabel(reason: string): string {
  return LOGIN_REASON_LABELS[reason] ?? reason
}

/** Giá trị trong `changes` → chữ dễ đọc: rỗng là "—", boolean là Có/Không, danh sách nối bằng dấu phẩy, `***` là đã ẩn. */
export function formatChangeValue(value: unknown): string {
  if (value === null || value === undefined || value === '') return '—'
  if (value === '***') return 'Đã ẩn'
  if (typeof value === 'boolean') return value ? 'Có' : 'Không'
  if (Array.isArray(value)) return value.length === 0 ? '—' : value.map(formatChangeValue).join(', ')
  if (typeof value === 'object') return JSON.stringify(value)
  return String(value)
}

/** Một dòng thay đổi đã chuẩn hóa; `from` là "—" khi bản ghi chỉ có giá trị mới (thao tác tạo). */
export interface ChangeRow {
  field: string
  from: string
  to: string
}

/** `changes` dạng `{trường: {from?, to?}}` → danh sách dòng; giá trị không đúng dạng coi như giá trị mới. */
export function toChangeRows(changes: Record<string, unknown>): ChangeRow[] {
  return Object.entries(changes).map(([field, raw]) => {
    const isPair = typeof raw === 'object' && raw !== null && !Array.isArray(raw) && ('from' in raw || 'to' in raw)
    const pair = isPair ? (raw as { from?: unknown; to?: unknown }) : { to: raw }
    return { field, from: formatChangeValue(pair.from), to: formatChangeValue(pair.to) }
  })
}

/** Khoảng ngày có hợp lệ để gọi API không (rỗng một đầu là hợp lệ). */
export function isRangeValid(from: string, to: string): boolean {
  return from === '' || to === '' || from <= to
}

const logTimeFormat = new Intl.DateTimeFormat('vi-VN', {
  day: '2-digit',
  month: '2-digit',
  year: 'numeric',
  hour: '2-digit',
  minute: '2-digit',
  second: '2-digit',
  hour12: false,
  timeZone: BUSINESS_TIMEZONE,
})

/** Thời điểm UTC → `18/11/2026 10:30:05` theo giờ nghiệp vụ; nhật ký cần đủ năm và giây để đối chiếu. */
export function formatLogTime(iso: string): string {
  return logTimeFormat.format(new Date(iso))
}
