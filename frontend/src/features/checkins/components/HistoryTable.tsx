import { useState } from 'react'

import { formatClock, formatLongDate } from '@/lib/business-date'

import type { CheckinRecord } from '../types'
import { CheckinStatusLabel } from './CheckinStatusLabel'
import { HistoryExpandButton } from './HistoryExpandButton'
import { SnapshotTasks } from './SnapshotTasks'

interface RowProps {
  record: CheckinRecord
  showEmployee: boolean
  columnCount: number
}

function HistoryTableRow({ record, showEmployee, columnCount }: RowProps) {
  const [open, setOpen] = useState(false)
  const dateText = formatLongDate(record.business_date)

  return (
    <>
      <tr className="border-b border-line align-top hover:bg-canvas/50">
        <td className="whitespace-nowrap px-4 py-3 font-medium text-ink">{dateText}</td>
        {showEmployee && <td className="px-4 py-3 text-ink">{record.employee_name ?? 'Nhân viên không còn'}</td>}
        <td className="px-4 py-3">
          <CheckinStatusLabel item={{ status: record.status, is_overdue: false, exempt_reason: null }} />
        </td>
        <td className="whitespace-nowrap px-4 py-3 tabular-nums text-ink-muted">{formatClock(record.confirmed_at)}</td>
        <td className="max-w-xs break-words px-4 py-3 text-ink-muted">{record.note ?? '—'}</td>
        <td className="px-4 py-3 text-right">
          <HistoryExpandButton expanded={open} onToggle={() => setOpen((v) => !v)} describe={dateText} />
        </td>
      </tr>
      {open && (
        <tr className="border-b border-line bg-canvas/60">
          <td colSpan={columnCount} className="px-4 py-3">
            <SnapshotTasks tasks={record.tasks} />
          </td>
        </tr>
      )}
    </>
  )
}

/** Bảng lịch sử cho màn hình rộng (từ `md`); trên điện thoại dùng `HistoryRows`. */
export function HistoryTable({ items, showEmployee }: { items: CheckinRecord[]; showEmployee: boolean }) {
  const columnCount = showEmployee ? 6 : 5
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Ngày</th>
            {showEmployee && <th scope="col" className="px-4 py-3">Nhân viên</th>}
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">Xác nhận lúc</th>
            <th scope="col" className="px-4 py-3">Ghi chú</th>
            <th scope="col" className="px-4 py-3"><span className="sr-only">Danh sách việc</span></th>
          </tr>
        </thead>
        <tbody>
          {items.map((record) => (
            <HistoryTableRow key={record.id} record={record} showEmployee={showEmployee} columnCount={columnCount} />
          ))}
        </tbody>
      </table>
    </div>
  )
}
