import type { ReactNode } from 'react'

import { StatusLabel } from '@/components/ui/StatusLabel'

/** Không có `danger`: theo DESIGN.md Nguy Hiểm chỉ dành cho lỗi thật, không cho trạng thái phân bổ (trễ, quá hạn là Cảnh Báo). */
export type Tone = 'success' | 'warning' | 'quiet'

const BAR: Record<Tone, string> = {
  success: 'bg-success',
  warning: 'bg-warning',
  quiet: 'bg-quiet',
}

interface DistributionRowProps {
  icon: ReactNode
  label: string
  tone: Tone
  count: number
  /** Mẫu số để tính độ dài thanh và phần trăm. */
  total: number
}

/**
 * Một hàng của biểu đồ phân bổ: nhãn (biểu tượng + chữ + màu) · thanh ngang · số và phần trăm.
 * Thanh chỉ là phần trực quan phụ (`aria-hidden`); thông tin đầy đủ nằm ở chữ và số, nên màu không là kênh duy nhất.
 */
export function DistributionRow({ icon, label, tone, count, total }: DistributionRowProps) {
  const percent = total > 0 ? Math.round((count / total) * 100) : 0
  return (
    // Điện thoại: hàng 1 là nhãn (co giãn, được xuống dòng) + số; hàng 2 là thanh chiếm trọn bề ngang. Cột nhãn cố định
    // 8.5rem trước đây quá hẹp cho "Chưa xác nhận · quá hạn" nên bị thanh đè. Từ `md`: nhãn 15rem đủ cho nhãn dài nhất,
    // thanh nằm giữa, số bên phải. Đặt vị trí lưới tường minh để giữ thứ tự DOM (nhãn, thanh, số) cho trình đọc màn hình.
    <li className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-x-3 gap-y-1.5 py-2 md:min-h-9 md:grid-cols-[15rem_minmax(0,1fr)_6rem] md:py-1">
      <div className="col-start-1 row-start-1 min-w-0 md:col-start-1">
        <StatusLabel tone={tone} emphasis="quiet" icon={icon}>
          {label}
        </StatusLabel>
      </div>
      <div
        aria-hidden="true"
        className="col-span-2 col-start-1 row-start-2 h-2 overflow-hidden rounded-full bg-line-soft md:col-span-1 md:col-start-2 md:row-start-1"
      >
        <div className={`h-full rounded-full ${BAR[tone]}`} style={{ width: `${percent}%` }} />
      </div>
      <p className="col-start-2 row-start-1 whitespace-nowrap text-right text-label tabular-nums text-ink md:col-start-3">
        <span className="font-medium">{count}</span>
        <span className="text-meta text-ink-muted"> · {percent}%</span>
      </p>
    </li>
  )
}
