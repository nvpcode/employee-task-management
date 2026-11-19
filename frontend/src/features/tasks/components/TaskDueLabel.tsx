import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { formatDayMonth } from '@/lib/business-date'

import type { Task } from '../types'

/** Hạn của task. Quá hạn là ngoại lệ nên nổi bật (biểu tượng + chữ + màu); còn hạn chỉ là chữ thường. */
export function TaskDueLabel({ task }: { task: Task }) {
  if (!task.due_date) return <span className="text-meta text-ink-muted">Không có hạn</span>
  if (task.is_overdue) {
    return (
      <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
        Quá hạn · hạn {formatDayMonth(task.due_date)}
      </StatusLabel>
    )
  }
  return <span className="text-meta text-ink-muted">Hạn {formatDayMonth(task.due_date)}</span>
}
