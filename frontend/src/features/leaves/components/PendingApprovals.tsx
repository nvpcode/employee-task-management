import { useId, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'

import { useDecideLeave, useLeaves } from '../hooks'
import type { Leave } from '../types'
import { LeaveRow } from './LeaveRow'

/** Duyệt ngay bằng một lần bấm; từ chối mở ô lý do (bắt buộc) để nhân viên biết vì sao và xin lại cho đúng. */
function DecisionActions({ leave }: { leave: Leave }) {
  const noteId = useId()
  const decide = useDecideLeave()
  const [rejecting, setRejecting] = useState(false)
  const [note, setNote] = useState('')

  if (rejecting) {
    return (
      <div className="flex w-full flex-col gap-2 sm:w-64">
        <label htmlFor={noteId} className="text-label font-medium text-ink">
          Lý do từ chối (bắt buộc)
        </label>
        <textarea
          id={noteId}
          rows={2}
          maxLength={300}
          value={note}
          onChange={(event) => setNote(event.target.value)}
          className="w-full rounded-md border border-line bg-surface px-3 py-2 text-body text-ink"
        />
        <div className="flex gap-2">
          <Button
            loading={decide.isPending}
            disabled={!note.trim()}
            onClick={() => decide.mutate({ leaveId: leave.id, action: 'reject', note: note.trim() })}
          >
            Xác nhận từ chối
          </Button>
          <Button variant="ghost" onClick={() => setRejecting(false)}>
            Quay lại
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

  return (
    <div className="flex flex-col gap-2">
      <div className="flex gap-2">
        <Button loading={decide.isPending} onClick={() => decide.mutate({ leaveId: leave.id, action: 'approve' })}>
          Duyệt
        </Button>
        <Button variant="secondary" disabled={decide.isPending} onClick={() => setRejecting(true)}>
          Từ chối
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

/** Đơn đã qua ngày nghỉ lên đầu (cần xử lý gấp), sau đó đơn nghỉ sớm hơn lên trước. */
function byUrgency(a: Leave, b: Leave): number {
  if (a.is_past !== b.is_past) return a.is_past ? -1 : 1
  return a.from_date.localeCompare(b.from_date)
}

/**
 * Đơn đang chờ duyệt trong phạm vi của người dùng (quản lý: nhóm trực tiếp; HR/ADMIN: toàn công ty).
 * Đơn của chính mình không hiện ở đây vì không ai được tự duyệt đơn của mình.
 */
export function PendingApprovals({ myId }: { myId: string }) {
  const { data, error, isPending, refetch } = useLeaves({ status: 'pending' })
  const items = (data?.items.filter((leave) => leave.employee_id !== myId) ?? []).sort(byUrgency)

  return (
    <section aria-labelledby="pending-leaves" className="rounded-lg border border-line bg-surface">
      <h2 id="pending-leaves" className="border-b border-line px-4 py-3 text-heading font-semibold text-ink md:px-5">
        Chờ tôi duyệt
        {items.length > 0 && <span className="ml-2 text-label font-medium text-ink-muted tabular-nums">{items.length}</span>}
      </h2>
      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : items.length === 0 ? (
        <div className="p-4 md:p-5">
          <EmptyState message="Không có đơn nào đang chờ bạn duyệt." />
        </div>
      ) : (
        <ul className="divide-y divide-line-soft">
          {items.map((leave) => (
            <LeaveRow key={leave.id} leave={leave} showEmployee actions={<DecisionActions leave={leave} />} />
          ))}
        </ul>
      )}
    </section>
  )
}
