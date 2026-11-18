import { getErrorMessage } from '@/lib/api/errors'

import { useReplaceChecklist } from '../hooks'
import type { Task } from '../types'

/** Checklist của một task: tick/bỏ tick lưu ngay. Mỗi lần lưu gửi lại cả danh sách (API thay thế toàn bộ). */
export function TaskChecklist({ task }: { task: Task }) {
  const replace = useReplaceChecklist()

  if (task.checklist.length === 0) return null

  const toggle = (itemId: string) => {
    const items = task.checklist.map((item) => (item.id === itemId ? { ...item, done: !item.done } : item))
    replace.mutate({ taskId: task.id, items })
  }

  return (
    <div className="mt-3">
      <ul aria-label={`Checklist của việc ${task.title}`} className="flex flex-col">
        {task.checklist.map((item) => (
          <li key={item.id}>
            {/* Cả dòng là vùng chạm (44px trên điện thoại); hộp tick vẫn là input thật nên bàn phím/trình đọc dùng được. */}
            <label className="flex min-h-11 cursor-pointer items-center gap-3 rounded-md px-1 text-label text-ink md:min-h-9">
              <input
                type="checkbox"
                checked={item.done}
                disabled={replace.isPending}
                onChange={() => toggle(item.id)}
                className="size-5 shrink-0"
              />
              <span className={item.done ? 'text-ink-muted line-through' : ''}>{item.title}</span>
            </label>
          </li>
        ))}
      </ul>
      {replace.isError && (
        <p role="alert" className="mt-1 text-meta font-medium text-danger">
          {getErrorMessage(replace.error)} Thử tick lại một lần nữa.
        </p>
      )}
    </div>
  )
}
