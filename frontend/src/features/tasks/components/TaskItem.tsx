import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { formatDayMonth } from '@/lib/business-date'

import { TASK_PRIORITY_LABELS } from '../labels'
import type { Task, TaskStatus } from '../types'
import { TaskChecklist } from './TaskChecklist'
import { TaskStatusSelect } from './TaskStatusSelect'

interface TaskItemProps {
  task: Task
  onStatusChanged?: (task: Task, status: TaskStatus) => void
}

/**
 * Một việc trong danh sách hôm nay: tên, thông tin ngoại lệ (ưu tiên cao, quá hạn), trạng thái và checklist.
 * Thông tin bình thường (ưu tiên trung bình/thấp, còn hạn) không hiện để dòng đỡ nhiễu; ngoại lệ mới nổi lên.
 */
export function TaskItem({ task, onStatusChanged }: TaskItemProps) {
  const showPriority = task.priority === 'high' || task.priority === 'urgent'
  const doneCount = task.checklist.filter((item) => item.done).length

  return (
    <li className="px-4 py-4 md:px-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0">
          <p className="text-body font-medium text-ink">{task.title}</p>
          <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-meta text-ink-muted">
            {showPriority && <span className="font-semibold text-ink">Ưu tiên: {TASK_PRIORITY_LABELS[task.priority]}</span>}
            {task.due_date && !task.is_overdue && <span>Hạn {formatDayMonth(task.due_date)}</span>}
            {task.checklist.length > 0 && (
              <span className="tabular-nums">
                Checklist {doneCount}/{task.checklist.length}
              </span>
            )}
          </div>
          {task.is_overdue && task.due_date && (
            <div className="mt-2">
              <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
                Quá hạn · hạn {formatDayMonth(task.due_date)}
              </StatusLabel>
            </div>
          )}
        </div>
        <TaskStatusSelect task={task} onChanged={onStatusChanged} />
      </div>
      <TaskChecklist task={task} />
    </li>
  )
}
