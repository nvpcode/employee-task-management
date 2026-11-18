import { useId, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'
import { todayInBusinessTz } from '@/lib/business-date'

import { useDecideLeave, useLeaves } from '../hooks'
import type { Leave } from '../types'
import { LeaveRow } from './LeaveRow'

/**
 * Hủy đơn, có bước xác nhận ngay tại chỗ. Luật (khớp backend, backend quyết định thật):
 * - đơn chờ duyệt: chủ đơn hủy bất cứ lúc nào;
 * - đơn đã duyệt: chủ đơn chỉ hủy TRƯỚC ngày nghỉ; từ ngày nghỉ trở đi chỉ HR/ADMIN hủy và phải ghi lý do.
 */
function CancelAction({ leave }: { leave: Leave }) {
  const me = useCurrentUser()
  const noteId = useId()
  const decide = useDecideLeave()
  const [confirming, setConfirming] = useState(false)
  const [note, setNote] = useState('')

  const isHr = me.role === 'HR' || me.role === 'ADMIN'
  const started = leave.status === 'approved' && leave.from_date <= todayInBusinessTz()

  if (leave.status !== 'pending' && leave.status !== 'approved') return null
  if (started && !isHr) {
    return <p className="max-w-56 text-meta text-ink-muted">Đã tới ngày nghỉ. Liên hệ Nhân sự nếu cần hủy.</p>
  }
  if (!confirming) {
    return (
      <Button variant="ghost" onClick={() => setConfirming(true)}>
        Hủy đơn
      </Button>
    )
  }

  const needsNote = started && isHr
  return (
    <div className="flex w-full flex-col gap-2 sm:w-64">
      <p className="text-label text-ink">Hủy đơn nghỉ này?</p>
      {needsNote && (
        <div className="flex flex-col gap-1.5">
          <label htmlFor={noteId} className="text-label font-medium text-ink">
            Lý do hủy (bắt buộc)
          </label>
          <textarea
            id={noteId}
            rows={2}
            maxLength={300}
            value={note}
            onChange={(event) => setNote(event.target.value)}
            className="w-full rounded-md border border-line bg-surface px-3 py-2 text-body text-ink"
          />
        </div>
      )}
      <div className="flex gap-2">
        <Button
          variant="secondary"
          loading={decide.isPending}
          disabled={needsNote && !note.trim()}
          onClick={() => decide.mutate({ leaveId: leave.id, action: 'cancel', note: note.trim() || undefined })}
        >
          Hủy đơn
        </Button>
        <Button variant="ghost" onClick={() => setConfirming(false)}>
          Giữ lại
        </Button>
      </div>
      {decide.isError && (
        <p role="alert" className="text-meta font-medium text-danger">
          {getErrorMessage(decide.error)}
        </p>
      )}
    </div>
  )
}

/** Đơn nghỉ của chính mình (nhiều nhất 50 đơn gần đây theo thứ tự backend trả). */
export function MyLeaves({ employeeId }: { employeeId: string }) {
  const { data, error, isPending, refetch } = useLeaves({ employeeId })

  return (
    <section aria-labelledby="my-leaves" className="rounded-lg border border-line bg-surface">
      <h2 id="my-leaves" className="border-b border-line px-4 py-3 text-heading font-semibold text-ink md:px-5">
        Đơn của tôi
      </h2>
      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : data.items.length === 0 ? (
        <div className="p-4 md:p-5">
          <EmptyState message="Bạn chưa có đơn nghỉ nào." />
        </div>
      ) : (
        <ul className="divide-y divide-line-soft">
          {data.items.map((leave) => (
            <LeaveRow key={leave.id} leave={leave} actions={<CancelAction leave={leave} />} />
          ))}
        </ul>
      )}
    </section>
  )
}
