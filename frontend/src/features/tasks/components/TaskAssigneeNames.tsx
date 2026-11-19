import type { TaskAssignee } from '../types'

const MAX_SHOWN = 2

/** Tên người phụ trách, rút gọn "A, B +3" khi đông người; đầy đủ tên nằm trong `title` để rê chuột xem. */
export function TaskAssigneeNames({ assignees }: { assignees: TaskAssignee[] }) {
  if (assignees.length === 0) return <span className="text-ink-muted">Chưa giao</span>
  const all = assignees.map((assignee) => assignee.full_name).join(', ')
  const shown = assignees
    .slice(0, MAX_SHOWN)
    .map((assignee) => assignee.full_name)
    .join(', ')
  const rest = assignees.length - MAX_SHOWN
  return (
    <span title={all}>
      {shown}
      {rest > 0 && ` +${rest}`}
    </span>
  )
}
