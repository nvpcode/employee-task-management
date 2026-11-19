import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { TASK_STATUS_LABELS } from '../labels'
import type { TaskStatus } from '../types'

/** Biểu tượng "đang làm": vòng tròn nửa tô, khác với vòng rỗng của "chưa làm". `ui/icons` chưa có nên vẽ tại đây. */
function HalfCircleIcon({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={`shrink-0 ${className ?? ''}`}
    >
      <circle cx="12" cy="12" r="9" />
      <path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" />
    </svg>
  )
}

/**
 * Nhãn trạng thái của task. Trạng thái bình thường (chưa làm, đang làm, hoàn thành, đã hủy) để dạng nhẹ;
 * chỉ "đang vướng" nổi bật vì cần người quản lý để ý.
 */
export function TaskStatusLabel({ status }: { status: TaskStatus }) {
  const text = TASK_STATUS_LABELS[status]
  switch (status) {
    case 'blocked':
      return (
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'done':
      return (
        <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'cancelled':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'in_progress':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<HalfCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'todo':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<CircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
  }
}
