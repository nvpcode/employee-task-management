import { Button } from '@/components/ui/Button'

import type { Task } from '../types'
import { TaskAssigneeNames } from './TaskAssigneeNames'
import { TaskDueLabel } from './TaskDueLabel'
import { TaskPriorityLabel } from './TaskPriorityLabel'
import { TaskProgress } from './TaskProgress'
import { TaskStatusLabel } from './TaskStatusLabel'

interface TaskTableProps {
  tasks: Task[]
  onEdit: (task: Task) => void
}

/** Bảng công việc cho màn hình rộng (từ `md`); trên điện thoại dùng `TaskRows`. */
export function TaskTable({ tasks, onEdit }: TaskTableProps) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Công việc</th>
            <th scope="col" className="px-4 py-3">Người phụ trách</th>
            <th scope="col" className="px-4 py-3">Ưu tiên</th>
            <th scope="col" className="px-4 py-3">Hạn</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">
              <span className="sr-only">Thao tác</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {tasks.map((task) => (
            <tr key={task.id} className="border-b border-line align-top last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3">
                <p className="font-medium text-ink">{task.title}</p>
                <TaskProgress task={task} />
              </td>
              <td className="px-4 py-3 text-ink">
                <TaskAssigneeNames assignees={task.assignees} />
              </td>
              <td className="px-4 py-3">
                <TaskPriorityLabel priority={task.priority} showNormal />
              </td>
              <td className="px-4 py-3">
                <TaskDueLabel task={task} />
              </td>
              <td className="px-4 py-3">
                <TaskStatusLabel status={task.status} />
              </td>
              <td className="whitespace-nowrap px-4 py-2 text-right">
                {/* Cùng nhãn và kiểu `secondary` với `TaskRows` để nút nhìn ra là nút ở mọi cỡ màn hình; `aria-label`
                    thêm tên việc vì cả cột có nhiều nút "Sửa việc" giống nhau. */}
                <Button variant="secondary" aria-label={`Sửa việc ${task.title}`} onClick={() => onEdit(task)}>
                  Sửa việc
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
