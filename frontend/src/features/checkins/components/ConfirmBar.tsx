import { useId, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { getErrorMessage } from '@/lib/api/errors'

import { useConfirmCheckin } from '../hooks'

const MAX_NOTE = 500

/**
 * Khu xác nhận kế hoạch hôm nay: một nút chính, ghi chú tùy chọn ẩn sau liên kết. Trên điện thoại dính ở cạnh dưới
 * màn hình để luôn với tới được; trên màn hình rộng nằm ngay sau danh sách việc. Chỉ hiển thị khi chưa xác nhận.
 */
export function ConfirmBar() {
  const noteId = useId()
  const [showNote, setShowNote] = useState(false)
  const [note, setNote] = useState('')
  const confirm = useConfirmCheckin()

  const submit = () => {
    const clean = note.trim()
    confirm.mutate(clean ? clean : null)
  }

  return (
    <div className="sticky bottom-0 -mx-4 border-t border-line bg-surface px-4 py-3 md:static md:mx-0 md:rounded-lg md:border md:px-5 md:py-4">
      {showNote && (
        <div className="mb-3">
          <label htmlFor={noteId} className="text-label font-medium text-ink">
            Ghi chú (không bắt buộc)
          </label>
          <textarea
            id={noteId}
            value={note}
            maxLength={MAX_NOTE}
            rows={3}
            onChange={(event) => setNote(event.target.value)}
            className="mt-1.5 w-full rounded-md border border-line bg-surface px-3 py-2 text-body text-ink"
          />
          <p className="mt-1 text-meta text-ink-muted tabular-nums">
            {note.length}/{MAX_NOTE} ký tự
          </p>
        </div>
      )}

      {confirm.isError && (
        <div className="mb-3">
          <InlineAlert hint="Bạn chưa được ghi nhận xác nhận. Kiểm tra kết nối rồi bấm lại.">
            {getErrorMessage(confirm.error)}
          </InlineAlert>
        </div>
      )}

      <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
        <Button loading={confirm.isPending} onClick={submit} className="w-full sm:w-auto">
          Xác nhận kế hoạch hôm nay
        </Button>
        {!showNote && (
          <button
            type="button"
            onClick={() => setShowNote(true)}
            className="min-h-11 text-label font-medium text-accent underline underline-offset-2 md:min-h-10"
          >
            Thêm ghi chú
          </button>
        )}
      </div>
    </div>
  )
}
