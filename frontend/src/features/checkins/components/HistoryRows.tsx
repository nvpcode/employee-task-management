import { useState } from 'react'

import { formatClock, formatLongDate } from '@/lib/business-date'

import type { CheckinRecord } from '../types'
import { CheckinStatusLabel } from './CheckinStatusLabel'
import { HistoryExpandButton } from './HistoryExpandButton'
import { SnapshotTasks } from './SnapshotTasks'

function HistoryRow({ record, showEmployee }: { record: CheckinRecord; showEmployee: boolean }) {
  const [open, setOpen] = useState(false)
  const dateText = formatLongDate(record.business_date)

  return (
    <li className="px-4 py-3.5">
      <p className="font-medium text-ink">{dateText}</p>
      {showEmployee && <p className="text-meta text-ink-muted">{record.employee_name ?? 'Nhân viên không còn'}</p>}
      <div className="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1">
        <CheckinStatusLabel item={{ status: record.status, is_overdue: false, exempt_reason: null }} />
        <span className="text-meta text-ink-muted tabular-nums">Xác nhận lúc {formatClock(record.confirmed_at)}</span>
      </div>
      {record.note && <p className="mt-2 break-words text-label text-ink-muted">Ghi chú: {record.note}</p>}
      <div className="-ml-2 mt-1">
        <HistoryExpandButton expanded={open} onToggle={() => setOpen((v) => !v)} describe={dateText} />
      </div>
      {open && (
        <div className="mt-2 rounded-md bg-canvas/60 p-3">
          <SnapshotTasks tasks={record.tasks} />
        </div>
      )}
    </li>
  )
}

/** Lịch sử cho điện thoại: mỗi lần xác nhận một hàng xếp chồng, danh sách việc mở nội tuyến. */
export function HistoryRows({ items, showEmployee }: { items: CheckinRecord[]; showEmployee: boolean }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((record) => (
        <HistoryRow key={record.id} record={record} showEmployee={showEmployee} />
      ))}
    </ul>
  )
}
