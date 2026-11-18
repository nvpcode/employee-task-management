import { formatClock } from '@/lib/business-date'

import type { TeamStatusItem } from '../types'
import { CheckinStatusLabel } from './CheckinStatusLabel'

/** Danh sách trạng thái nhóm cho điện thoại: mỗi người một hàng đủ tên, mã, trạng thái và giờ xác nhận (không cắt cột). */
export function TeamStatusRows({ items }: { items: TeamStatusItem[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((item) => (
        <li key={item.employee_id} className="px-4 py-3.5">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="font-medium text-ink">{item.full_name}</p>
              <p className="text-meta text-ink-muted tabular-nums">{item.employee_code}</p>
            </div>
            {item.confirmed_at && (
              <p className="shrink-0 text-meta text-ink-muted tabular-nums">Lúc {formatClock(item.confirmed_at)}</p>
            )}
          </div>
          <div className="mt-2">
            <CheckinStatusLabel item={item} />
          </div>
        </li>
      ))}
    </ul>
  )
}
