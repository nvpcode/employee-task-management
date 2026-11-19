import { EmptyState } from '@/components/ui/StatePanels'
import { formatClock, formatDayMonth } from '@/lib/business-date'

import type { CheckinRow } from '../types'
import { AttentionStatusLabel } from './AttentionStatusLabel'

interface AttentionListProps {
  items: CheckinRow[]
  total: number
  truncated: boolean
  /** true khi đang xem danh sách mặc định (chưa xác nhận + trễ); chỉ ảnh hưởng câu nói khi danh sách trống. */
  isDefaultList: boolean
}

const rowKey = (row: CheckinRow) => `${row.employee_id}-${row.business_date}`

/** Bảng cho màn hình rộng (từ `md`). */
function AttentionTable({ items }: { items: CheckinRow[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Ngày</th>
            <th scope="col" className="px-4 py-3">Họ tên</th>
            <th scope="col" className="px-4 py-3">Phòng ban</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">Xác nhận lúc</th>
          </tr>
        </thead>
        <tbody>
          {items.map((row) => (
            <tr key={rowKey(row)} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{formatDayMonth(row.business_date)}</td>
              <td className="px-4 py-3">
                <span className="font-medium text-ink">{row.full_name}</span>
                <span className="ml-2 text-meta tabular-nums text-ink-muted">{row.employee_code}</span>
              </td>
              <td className="px-4 py-3 text-ink-muted">{row.department_name ?? '—'}</td>
              <td className="px-4 py-3">
                <AttentionStatusLabel row={row} />
              </td>
              <td className="px-4 py-3 tabular-nums text-ink-muted">
                {row.confirmed_at ? formatClock(row.confirmed_at) : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

/** Bản hàng xếp chồng cho điện thoại: mỗi dòng đủ tên, mã, phòng ban, trạng thái và giờ xác nhận (không cắt cột). */
function AttentionRows({ items }: { items: CheckinRow[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((row) => (
        <li key={rowKey(row)} className="px-4 py-3.5">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="font-medium text-ink">{row.full_name}</p>
              <p className="text-meta tabular-nums text-ink-muted">
                {row.employee_code}
                {row.department_name ? ` · ${row.department_name}` : ''}
              </p>
            </div>
            <p className="shrink-0 text-meta tabular-nums text-ink-muted">
              {formatDayMonth(row.business_date)}
              {row.confirmed_at ? ` · ${formatClock(row.confirmed_at)}` : ''}
            </p>
          </div>
          <div className="mt-2">
            <AttentionStatusLabel row={row} />
          </div>
        </li>
      ))}
    </ul>
  )
}

/** Danh sách người cần chú ý (chưa xác nhận, trễ) để quản lý/HR nhắc ngay. */
export function AttentionList({ items, total, truncated, isDefaultList }: AttentionListProps) {
  return (
    <section aria-labelledby="dashboard-attention" className="flex flex-col gap-3">
      <div className="flex flex-col gap-1">
        <h2 id="dashboard-attention" className="text-heading font-semibold text-ink">
          Cần chú ý
        </h2>
        {total > 0 && (
          <p className="text-meta text-ink-muted tabular-nums">
            {truncated ? `Hiển thị ${items.length} trên ${total} dòng. Hãy thu hẹp khoảng ngày hoặc phòng ban.` : `${total} dòng`}
          </p>
        )}
      </div>

      {items.length === 0 ? (
        <EmptyState
          message={
            isDefaultList
              ? 'Không có ai chưa xác nhận hoặc trễ trong khoảng này.'
              : 'Không có dòng nào khớp trạng thái đã chọn trong khoảng này.'
          }
        />
      ) : (
        <>
          <div className="hidden md:block">
            <AttentionTable items={items} />
          </div>
          <div className="md:hidden">
            <AttentionRows items={items} />
          </div>
        </>
      )}
    </section>
  )
}
