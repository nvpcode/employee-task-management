import type { ReactNode } from 'react'

type Tone = 'success' | 'warning' | 'danger' | 'quiet'

const TEXT: Record<Tone, string> = {
  success: 'text-success',
  warning: 'text-warning',
  danger: 'text-danger',
  quiet: 'text-quiet',
}

const SOFT: Record<Tone, string> = {
  success: 'bg-success-soft',
  warning: 'bg-warning-soft',
  danger: 'bg-danger-soft',
  quiet: 'bg-quiet-soft',
}

interface StatusLabelProps {
  tone: Tone
  icon: ReactNode
  children: ReactNode
  /**
   * `strong`: viên thuốc có nền màu, dành cho trạng thái cần để ý (ngoại lệ).
   * `quiet`: chỉ biểu tượng màu + chữ xám, dành cho trạng thái bình thường lặp ở mọi dòng để không gây nhiễu.
   */
  emphasis?: 'strong' | 'quiet'
}

/** Nhãn trạng thái: luôn có biểu tượng + chữ + màu, màu không bao giờ là kênh duy nhất. */
export function StatusLabel({ tone, icon, children, emphasis = 'strong' }: StatusLabelProps) {
  if (emphasis === 'quiet') {
    return (
      <span className="inline-flex items-center gap-1.5 whitespace-nowrap text-meta font-medium text-ink-muted">
        <span className={TEXT[tone]}>{icon}</span>
        {children}
      </span>
    )
  }
  return (
    <span
      className={`inline-flex items-center gap-1.5 whitespace-nowrap rounded-full px-2.5 py-1 text-meta font-medium ${SOFT[tone]} ${TEXT[tone]}`}
    >
      {icon}
      {children}
    </span>
  )
}
