import type { ReactNode } from 'react'

type Tone = 'neutral' | 'success' | 'danger'

const TONE_CLASSES: Record<Tone, string> = {
  neutral: 'bg-canvas text-ink-muted',
  success: 'bg-success-soft text-success',
  danger: 'bg-danger-soft text-danger',
}

/** Nhãn nhỏ thể hiện trạng thái (đang làm việc, đã nghỉ...). Màu luôn đi kèm chữ, không chỉ dựa vào màu. */
export function Badge({ tone = 'neutral', children }: { tone?: Tone; children: ReactNode }) {
  return (
    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${TONE_CLASSES[tone]}`}>
      {children}
    </span>
  )
}
