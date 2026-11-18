import { useId, useRef, useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { getErrorMessage } from '@/lib/api/errors'

import { useCreatePersonalTask } from '../hooks'

/**
 * Thêm nhanh một việc cá nhân bằng một dòng: gõ tên rồi Enter. Ô nhập giữ nguyên con trỏ sau khi thêm để gõ tiếp;
 * chi tiết (hạn, checklist) chỉnh ở nơi khác. Việc tạo ra tự giao cho chính người dùng (backend quyết định).
 */
export function QuickAddTask() {
  const id = useId()
  const inputRef = useRef<HTMLInputElement>(null)
  const [title, setTitle] = useState('')
  const create = useCreatePersonalTask()

  const submit = (event: FormEvent) => {
    event.preventDefault()
    const clean = title.trim()
    if (!clean || create.isPending) return
    create.mutate(clean, {
      onSuccess: () => {
        setTitle('')
        inputRef.current?.focus()
      },
    })
  }

  return (
    <form onSubmit={submit} className="px-4 py-4 md:px-5">
      <label htmlFor={id} className="text-label font-medium text-ink">
        Thêm việc cá nhân cho hôm nay
      </label>
      <div className="mt-1.5 flex gap-2">
        <input
          ref={inputRef}
          id={id}
          value={title}
          maxLength={200}
          onChange={(event) => setTitle(event.target.value)}
          placeholder="Ví dụ: Gửi báo giá cho khách"
          aria-describedby={create.isError ? `${id}-error` : undefined}
          className="h-11 min-w-0 flex-1 rounded-md border border-line bg-surface px-3 text-body text-ink md:h-10"
        />
        <Button type="submit" variant="secondary" loading={create.isPending} disabled={!title.trim()}>
          Thêm
        </Button>
      </div>
      {create.isError && (
        <p id={`${id}-error`} role="alert" className="mt-1.5 text-meta font-medium text-danger">
          {getErrorMessage(create.error)} Việc chưa được thêm, bạn có thể bấm Thêm lại.
        </p>
      )}
    </form>
  )
}
