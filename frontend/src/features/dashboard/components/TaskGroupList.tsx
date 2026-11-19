import { useState } from 'react'

import { Button } from '@/components/ui/Button'

import type { TaskGroupRow, TaskStatus } from '../types'
import { TASK_STATUS_META, TASK_STATUS_ORDER } from './task-status-meta'

const COLLAPSED_COUNT = 8

/** Nhãn ngắn cho tiêu đề cột; nhãn đầy đủ nằm ở `TASK_STATUS_META` và được đọc cho trình đọc màn hình. */
const SHORT_LABEL: Record<TaskStatus, string> = {
  todo: 'Chưa làm',
  in_progress: 'Đang làm',
  blocked: 'Đang vướng',
  done: 'Xong',
  cancelled: 'Hủy',
}

/** `withLabel`: bản xếp chồng không có tiêu đề cột nên cần chữ "quá hạn"; ô bảng chỉ hiện số vì tiêu đề cột đã nói. */
function OverdueText({ count, withLabel }: { count: number; withLabel?: boolean }) {
  return <span className="font-medium text-warning">{withLabel ? `${count} quá hạn` : count}</span>
}

/**
 * Ô quá hạn trong bảng: bằng 0 thì hiện "—" (bình thường thì im lặng) để mắt chỉ dừng ở các dòng thực sự có việc
 * quá hạn. Tiêu đề cột đã nói "Quá hạn" nên ô không cần lặp chữ; "—" có tên đọc riêng cho trình đọc màn hình.
 */
function OverdueCell({ count }: { count: number }) {
  if (count > 0) return <OverdueText count={count} />
  return (
    <span className="text-ink-muted">
      <span aria-hidden="true">—</span>
      <span className="sr-only">Không có việc quá hạn</span>
    </span>
  )
}

function GroupTable({ rows }: { rows: TaskGroupRow[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Tên</th>
            <th scope="col" className="px-3 py-3 text-right">Tổng</th>
            {TASK_STATUS_ORDER.map((status) => (
              <th key={status} scope="col" className="px-3 py-3 text-right">
                {SHORT_LABEL[status]}
              </th>
            ))}
            <th scope="col" className="px-4 py-3 text-right">Quá hạn</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.key ?? 'none'} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 font-medium text-ink">{row.name}</td>
              <td className="px-3 py-3 text-right tabular-nums text-ink">{row.counts.total}</td>
              {TASK_STATUS_ORDER.map((status) => (
                <td key={status} className="px-3 py-3 text-right tabular-nums text-ink-muted">
                  {row.counts[status]}
                </td>
              ))}
              <td className="px-4 py-3 text-right tabular-nums">
                <OverdueCell count={row.counts.overdue} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/** Bản hàng xếp chồng cho điện thoại: tên + tổng + quá hạn, bên dưới là số theo trạng thái bằng chữ đầy đủ. */
function GroupRows({ rows }: { rows: TaskGroupRow[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {rows.map((row) => (
        <li key={row.key ?? 'none'} className="px-4 py-3.5">
          <div className="flex items-start justify-between gap-3">
            <p className="min-w-0 font-medium text-ink">{row.name}</p>
            <p className="shrink-0 text-label tabular-nums text-ink">{row.counts.total} việc</p>
          </div>
          <p className="mt-1 text-meta tabular-nums text-ink-muted">
            {TASK_STATUS_ORDER.filter((status) => row.counts[status] > 0)
              .map((status) => `${TASK_STATUS_META[status].label} ${row.counts[status]}`)
              .join(' · ') || 'Chưa có việc'}
          </p>
          {/* Cùng quy tắc với ô "—" của bảng: chỉ hiện dòng quá hạn khi có, không in "0 quá hạn". */}
          {row.counts.overdue > 0 && (
            <p className="mt-0.5 text-meta tabular-nums">
              <OverdueText count={row.counts.overdue} withLabel />
            </p>
          )}
        </li>
      ))}
    </ul>
  )
}

interface TaskGroupListProps {
  title: string
  rows: TaskGroupRow[]
  emptyMessage: string
}

/** Phân bổ task theo một chiều (phòng ban hoặc người phụ trách); danh sách dài thu gọn, có nút xem tất cả. */
export function TaskGroupList({ title, rows, emptyMessage }: TaskGroupListProps) {
  const [expanded, setExpanded] = useState(false)
  const shown = expanded ? rows : rows.slice(0, COLLAPSED_COUNT)
  const hidden = rows.length - shown.length

  return (
    <div className="flex flex-col gap-2">
      <h3 className="text-label font-semibold text-ink">{title}</h3>
      {rows.length === 0 ? (
        <p className="text-label text-ink-muted">{emptyMessage}</p>
      ) : (
        <>
          <div className="hidden md:block">
            <GroupTable rows={shown} />
          </div>
          <div className="md:hidden">
            <GroupRows rows={shown} />
          </div>
          {rows.length > COLLAPSED_COUNT && (
            <div>
              <Button variant="ghost" onClick={() => setExpanded((value) => !value)} aria-expanded={expanded}>
                {expanded ? 'Thu gọn' : `Xem tất cả (còn ${hidden})`}
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  )
}
