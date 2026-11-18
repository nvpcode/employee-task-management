import { useId } from 'react'

import { ChevronDownIcon } from '@/components/ui/icons'
import { getErrorMessage } from '@/lib/api/errors'

import { TASK_STATUS_OPTIONS } from '../labels'
import { useUpdateTaskStatus } from '../hooks'
import type { Task, TaskStatus } from '../types'

interface TaskStatusSelectProps {
  task: Task
  /** Gọi sau khi đổi trạng thái thành công (màn "Hôm nay" dùng để thông báo khi việc hoàn thành biến khỏi danh sách). */
  onChanged?: (task: Task, status: TaskStatus) => void
}

/** Ô chọn trạng thái gọn trên từng việc. Nhãn ẩn trực quan nhưng có cho trình đọc màn hình. */
export function TaskStatusSelect({ task, onChanged }: TaskStatusSelectProps) {
  const id = useId()
  const update = useUpdateTaskStatus()

  const change = (status: TaskStatus) => {
    update.mutate({ taskId: task.id, status }, { onSuccess: () => onChanged?.(task, status) })
  }

  return (
    <div className="flex flex-col items-start gap-1">
      <label htmlFor={id} className="sr-only">
        Trạng thái của việc {task.title}
      </label>
      <div className="relative">
        <select
          id={id}
          value={task.status}
          disabled={update.isPending}
          aria-busy={update.isPending || undefined}
          onChange={(event) => change(event.target.value as TaskStatus)}
          className="h-11 appearance-none rounded-md border border-line bg-surface pl-3 pr-9 text-label text-ink md:h-9"
        >
          {TASK_STATUS_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
        <ChevronDownIcon className="pointer-events-none absolute right-2.5 top-1/2 size-4 -translate-y-1/2 text-ink-muted" />
      </div>
      {update.isError && (
        <p role="alert" className="text-meta font-medium text-danger">
          {getErrorMessage(update.error)}
        </p>
      )}
    </div>
  )
}
