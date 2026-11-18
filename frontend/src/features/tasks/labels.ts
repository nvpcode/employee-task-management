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
