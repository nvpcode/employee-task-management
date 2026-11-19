import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { TASK_PRIORITY_LABELS } from '../labels'
import type { TaskPriority } from '../types'

interface TaskPriorityLabelProps {
  priority: TaskPriority
  /** true: hiện cả mức thấp/trung bình dạng chữ thường (cột bảng); false: ẩn chúng để dòng đỡ nhiễu. */
  showNormal?: boolean
}

/** Chỉ ưu tiên cao và khẩn được nhấn mạnh; mức bình thường không cần gây chú ý. */
export function TaskPriorityLabel({ priority, showNormal = false }: TaskPriorityLabelProps) {
  if (priority === 'urgent') {
    return (
      <StatusLabel tone="danger" icon={<AlertCircleIcon className="size-4" />}>
        Ưu tiên: {TASK_PRIORITY_LABELS.urgent}
      </StatusLabel>
    )
  }
  if (priority === 'high') {
    return (
      <StatusLabel tone="warning" emphasis="quiet" icon={<AlertCircleIcon className="size-4" />}>
        Ưu tiên: {TASK_PRIORITY_LABELS.high}
      </StatusLabel>
    )
  }
  return showNormal ? <span className="text-meta text-ink-muted">{TASK_PRIORITY_LABELS[priority]}</span> : null
}
