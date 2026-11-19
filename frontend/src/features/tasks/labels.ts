import type { TaskPriority, TaskStatus } from './types'

/** Trạng thái người được giao tự đổi được trên màn "Hôm nay". "Đã hủy" do người quản lý task quyết định nên không có ở đây. */
export const TASK_STATUS_OPTIONS: ReadonlyArray<{ value: TaskStatus; label: string }> = [
  { value: 'todo', label: 'Chưa làm' },
  { value: 'in_progress', label: 'Đang làm' },
  { value: 'blocked', label: 'Đang vướng' },
  { value: 'done', label: 'Hoàn thành' },
]

export const TASK_PRIORITY_LABELS: Record<TaskPriority, string> = {
  low: 'Thấp',
  medium: 'Trung bình',
  high: 'Cao',
  urgent: 'Khẩn',
}

/** Mọi trạng thái, cho người quản lý task (có thêm "Đã hủy"). Thứ tự theo vòng đời công việc. */
export const ALL_TASK_STATUS_OPTIONS: ReadonlyArray<{ value: TaskStatus; label: string }> = [
  ...TASK_STATUS_OPTIONS,
  { value: 'cancelled', label: 'Đã hủy' },
]

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  todo: 'Chưa làm',
  in_progress: 'Đang làm',
  blocked: 'Đang vướng',
  done: 'Hoàn thành',
  cancelled: 'Đã hủy',
}

/** Ưu tiên từ thấp đến khẩn, dùng cho ô chọn. */
export const TASK_PRIORITY_OPTIONS: ReadonlyArray<{ value: TaskPriority; label: string }> = [
  { value: 'low', label: TASK_PRIORITY_LABELS.low },
  { value: 'medium', label: TASK_PRIORITY_LABELS.medium },
  { value: 'high', label: TASK_PRIORITY_LABELS.high },
  { value: 'urgent', label: TASK_PRIORITY_LABELS.urgent },
]
