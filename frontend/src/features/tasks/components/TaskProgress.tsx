import type { Task } from '../types'

/** Tiến độ checklist dạng "Checklist 2/5"; không hiện gì nếu task không có checklist. */
export function TaskProgress({ task }: { task: Task }) {
  if (task.checklist.length === 0) return null
  const done = task.checklist.filter((item) => item.done).length
  return (
    <span className="block tabular-nums text-meta text-ink-muted">
      Checklist {done}/{task.checklist.length}
    </span>
  )
}
