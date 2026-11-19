import { Button } from '@/components/ui/Button'

import type { Task } from '../types'
import { TaskAssigneeNames } from './TaskAssigneeNames'
import { TaskDueLabel } from './TaskDueLabel'
import { TaskPriorityLabel } from './TaskPriorityLabel'
import { TaskProgress } from './TaskProgress'
import { TaskStatusLabel } from './TaskStatusLabel'

interface TaskRowsProps {
  tasks: Task[]
  onEdit: (task: Task) => void
}

/**
 * Danh sách công việc cho điện thoại: mỗi việc một khối xếp chồng (tên, người phụ trách, trạng thái, hạn, tiến độ)
 * thay cho bảng nhiều cột bị cắt. Dùng từ dưới `md`; từ `md` trở lên dùng `TaskTable`.
 */
export function TaskRows({ tasks, onEdit }: TaskRowsProps) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {tasks.map((task) => (
        <li key={task.id} className="flex flex-col gap-2 px-4 py-3.5">
          <p className="font-medium text-ink">{task.title}</p>
          <p className="text-meta text-ink-muted">
            Giao cho: <TaskAssigneeNames assignees={task.assignees} />
          </p>
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
            <TaskStatusLabel status={task.status} />
            <TaskPriorityLabel priority={task.priority} />
            <TaskDueLabel task={task} />
            <TaskProgress task={task} />
          </div>
          <div>
            <Button variant="secondary" aria-label={`Sửa việc ${task.title}`} onClick={() => onEdit(task)}>
              Sửa việc
            </Button>
          </div>
        </li>
      ))}
    </ul>
  )
}
