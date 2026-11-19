import type { ReactNode } from 'react'

import { StatusLabel } from '@/components/ui/StatusLabel'

export type Tone = 'success' | 'warning' | 'danger' | 'quiet'

const BAR: Record<Tone, string> = {
  success: 'bg-success',
  warning: 'bg-warning',
  danger: 'bg-danger',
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
    <li className="grid min-h-11 grid-cols-[8.5rem_minmax(0,1fr)_5rem] items-center gap-3 md:min-h-9 md:grid-cols-[10rem_minmax(0,1fr)_6rem]">
      <StatusLabel tone={tone} emphasis="quiet" icon={icon}>
        {label}
      </StatusLabel>
      <div aria-hidden="true" className="h-2 overflow-hidden rounded-full bg-line-soft">
        <div className={`h-full rounded-full ${BAR[tone]}`} style={{ width: `${percent}%` }} />
      </div>
      <p className="text-right text-label tabular-nums text-ink">
        <span className="font-medium">{count}</span>
        <span className="text-meta text-ink-muted"> · {percent}%</span>
      </p>
    </li>
  )
}
