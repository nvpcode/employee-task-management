import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { formatDayMonth } from '@/lib/business-date'

import { taskPriorityText } from '../history-labels'
import type { SnapshotTask } from '../types'
import { SnapshotStatusLabel } from './SnapshotStatusLabel'

function SnapshotTaskItem({ task }: { task: SnapshotTask }) {
  const done = task.checklist.filter((item) => item.done).length
  const urgent = task.priority === 'urgent'
  const high = task.priority === 'high'

  return (
    <li className="py-3 first:pt-0 last:pb-0">
      <p className="break-words font-medium text-ink">{task.title}</p>
      <div className="mt-1.5 flex flex-wrap items-center gap-x-4 gap-y-1.5">
        <SnapshotStatusLabel status={task.status} />
        {(urgent || high) && (
          <StatusLabel
            tone={urgent ? 'danger' : 'warning'}
            emphasis={urgent ? 'strong' : 'quiet'}
            icon={<AlertCircleIcon className="size-4" />}
          >
            Ưu tiên: {taskPriorityText(task.priority)}
          </StatusLabel>
        )}
        <span className="text-meta text-ink-muted tabular-nums">
          {task.due_date ? `Hạn ${formatDayMonth(task.due_date)}` : 'Không có hạn'}
        </span>
        {task.checklist.length > 0 && (
          <span className="text-meta text-ink-muted tabular-nums">
            Checklist {done}/{task.checklist.length}
          </span>
        )}
      </div>
    </li>
  )
}

/**
 * Danh sách việc tại thời điểm xác nhận, mở nội tuyến dưới một dòng lịch sử. Đây là ảnh chụp lúc xác nhận nên có thể
 * khác trạng thái hiện tại của task; câu chú thích nói rõ để không bị hiểu nhầm là dữ liệu hiện hành.
 */
export function SnapshotTasks({ tasks }: { tasks: SnapshotTask[] }) {
  if (tasks.length === 0) {
    return <p className="text-label text-ink-muted">Lúc xác nhận không có việc nào được giao.</p>
  }
  return (
    <div>
      <p className="mb-2 text-meta text-ink-muted">Việc tại thời điểm xác nhận (không đổi khi việc được sửa về sau).</p>
      <ul className="divide-y divide-line">
        {tasks.map((task) => (
          <SnapshotTaskItem key={task.task_id} task={task} />
        ))}
      </ul>
    </div>
  )
}
