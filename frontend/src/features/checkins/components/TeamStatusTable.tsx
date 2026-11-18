import { formatClock } from '@/lib/business-date'

import type { TeamStatusItem } from '../types'
import { CheckinStatusLabel } from './CheckinStatusLabel'

/** Bảng trạng thái nhóm cho màn hình rộng (từ `md`); trên điện thoại dùng `TeamStatusRows`. */
export function TeamStatusTable({ items }: { items: TeamStatusItem[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Mã</th>
            <th scope="col" className="px-4 py-3">Họ tên</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">Xác nhận lúc</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.employee_id} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{item.employee_code}</td>
              <td className="px-4 py-3 font-medium text-ink">{item.full_name}</td>
              <td className="px-4 py-3">
                <CheckinStatusLabel item={item} />
              </td>
              <td className="px-4 py-3 tabular-nums text-ink-muted">
                {item.confirmed_at ? formatClock(item.confirmed_at) : '—'}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
