import { useId, useState } from 'react'

import { Button } from '@/components/ui/Button'

import { MAX_CHECKLIST_ITEMS, newDraftKey, type ChecklistDraft } from '../task-form-state'

interface ChecklistEditorProps {
  items: ChecklistDraft[]
  onChange: (items: ChecklistDraft[]) => void
  disabled?: boolean
}

/**
 * Soạn checklist con: thêm, đổi tên, sắp thứ tự (Lên/Xuống) và xóa. Nút nêu rõ hành động bằng chữ (kèm tên mục
 * cho trình đọc màn hình) thay vì biểu tượng trần. Trạng thái tick giữ nguyên ở đây; tick nhanh làm ở màn "Hôm nay".
 */
export function ChecklistEditor({ items, onChange, disabled }: ChecklistEditorProps) {
  const inputId = useId()
  const [newTitle, setNewTitle] = useState('')
  const full = items.length >= MAX_CHECKLIST_ITEMS

  const rename = (key: string, title: string) =>
    onChange(items.map((item) => (item.key === key ? { ...item, title } : item)))

  const remove = (key: string) => onChange(items.filter((item) => item.key !== key))

  const move = (index: number, offset: -1 | 1) => {
    const target = index + offset
    if (target < 0 || target >= items.length) return
    const next = [...items]
    ;[next[index], next[target]] = [next[target], next[index]]
    onChange(next)
  }

  const add = () => {
    const title = newTitle.trim()
    if (!title || full) return
    onChange([...items, { key: newDraftKey(), title, done: false }])
    setNewTitle('')
  }

  return (
    <fieldset disabled={disabled} className="flex flex-col gap-2">
      <legend className="text-label font-medium text-ink">Checklist con</legend>
      {items.length === 0 ? (
        <p className="text-label text-ink-muted">Chưa có mục nào. Thêm các bước nhỏ để người phụ trách tick dần.</p>
      ) : (
        <ol className="flex flex-col gap-3 md:gap-2">
          {items.map((item, index) => (
            <li key={item.key} className="flex flex-col gap-1.5 md:flex-row md:items-center md:gap-2">
              <input
                value={item.title}
                maxLength={200}
                aria-label={`Mục checklist ${index + 1}`}
                onChange={(event) => rename(item.key, event.target.value)}
                className="h-11 min-w-0 flex-1 rounded-md border border-line bg-surface px-3 text-body text-ink md:h-10"
              />
              <div className="flex gap-1">
                <Button
                  variant="ghost"
                  disabled={index === 0}
                  aria-label={`Đưa mục ${item.title || index + 1} lên trên`}
                  onClick={() => move(index, -1)}
                >
                  Lên
                </Button>
                <Button
                  variant="ghost"
                  disabled={index === items.length - 1}
                  aria-label={`Đưa mục ${item.title || index + 1} xuống dưới`}
                  onClick={() => move(index, 1)}
                >
                  Xuống
                </Button>
                <Button variant="ghost" aria-label={`Xóa mục ${item.title || index + 1}`} onClick={() => remove(item.key)}>
                  Xóa
                </Button>
              </div>
            </li>
          ))}
        </ol>
      )}
      <div className="mt-1 flex gap-2">
        <label htmlFor={inputId} className="sr-only">
          Tên mục checklist mới
        </label>
        <input
          id={inputId}
          value={newTitle}
          maxLength={200}
          disabled={full}
          placeholder="Ví dụ: Gửi bản nháp cho khách"
          onChange={(event) => setNewTitle(event.target.value)}
          onKeyDown={(event) => {
            // Enter trong ô này là thêm mục, không gửi cả form giao việc.
            if (event.key === 'Enter') {
              event.preventDefault()
              add()
            }
          }}
          className="h-11 min-w-0 flex-1 rounded-md border border-line bg-surface px-3 text-body text-ink md:h-10"
        />
        <Button variant="secondary" disabled={!newTitle.trim() || full} onClick={add}>
          Thêm mục
        </Button>
      </div>
      {full && <p className="text-meta text-ink-muted">Đã đủ {MAX_CHECKLIST_ITEMS} mục, hãy xóa bớt trước khi thêm.</p>}
    </fieldset>
  )
}
