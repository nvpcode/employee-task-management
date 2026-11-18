import type { ReactNode } from 'react'

import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { formatDateTime } from '@/lib/business-date'

import { LEAVE_TYPE_LABELS, formatLeavePeriod } from '../labels'
import type { Leave } from '../types'
import { LeaveStatusLabel } from './LeaveStatusLabel'

interface LeaveRowProps {
  leave: Leave
  /** Hiện tên người xin nghỉ (danh sách chờ duyệt); đơn của chính mình không cần. */
  showEmployee?: boolean
  actions?: ReactNode
}

/** Dòng "Duyệt bởi Trần Minh · 18/11 10:30" cho đơn đã được xử lý; ghi rõ người và lúc để truy vết. */
function ProcessedBy({ leave }: { leave: Leave }) {
  if (leave.status === 'cancelled' && leave.cancelled_at) {
    return (
      <p className="mt-1 max-w-prose text-meta text-ink-muted">
        Hủy bởi {leave.cancelled_by_name ?? 'người dùng'} · <span className="tabular-nums">{formatDateTime(leave.cancelled_at)}</span>
        {leave.cancel_note && <> · Lý do: {leave.cancel_note}</>}
      </p>
    )
  }
  if ((leave.status === 'approved' || leave.status === 'rejected') && leave.decided_at) {
    const verb = leave.status === 'approved' ? 'Duyệt' : 'Từ chối'
    return (
      <p className="mt-1 max-w-prose text-meta text-ink-muted">
        {verb} bởi {leave.decided_by_name ?? 'người duyệt'} · <span className="tabular-nums">{formatDateTime(leave.decided_at)}</span>
        {leave.decision_note && <> · {leave.status === 'rejected' ? 'Lý do' : 'Ghi chú'}: {leave.decision_note}</>}
      </p>
    )
  }
  return null
}

/** Một đơn nghỉ: khoảng ngày, loại, lý do, trạng thái, người xử lý và vùng thao tác. Một bố cục cho cả điện thoại lẫn máy tính. */
export function LeaveRow({ leave, showEmployee = false, actions }: LeaveRowProps) {
  const overdue = leave.status === 'pending' && leave.is_past

  return (
    <li className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-start sm:justify-between md:px-5">
      <div className="min-w-0">
        {showEmployee && <p className="font-medium text-ink">{leave.employee_name ?? 'Nhân viên'}</p>}
        <p className={showEmployee ? 'text-label text-ink' : 'text-body font-medium text-ink'}>
          <span className="tabular-nums">{formatLeavePeriod(leave)}</span> · {LEAVE_TYPE_LABELS[leave.type]}
        </p>
        {leave.reason && <p className="mt-1 max-w-prose whitespace-pre-line text-label text-ink-muted">{leave.reason}</p>}
        <div className="mt-2 flex flex-wrap items-center gap-2">
          <LeaveStatusLabel status={leave.status} />
          {overdue && (
            <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
              Đã qua ngày nghỉ, cần xử lý gấp
            </StatusLabel>
          )}
        </div>
        <ProcessedBy leave={leave} />
      </div>
      {actions && <div className="flex shrink-0 flex-wrap gap-2">{actions}</div>}
    </li>
  )
}
