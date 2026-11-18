import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { formatClock } from '@/lib/business-date'

import { EXEMPT_REASON_TEXT, formatDeadline } from '../deadline-text'
import type { Today } from '../types'

interface DayStatusCardProps {
  today: Today
  /** Số phút còn tới hạn theo giờ máy chủ (âm hoặc 0 khi đã qua hạn). */
  minutesLeft: number
}

/**
 * Trạng thái của ngày hôm nay, một trong bốn: chưa xác nhận (còn hạn / quá hạn), đã xác nhận (đúng giờ / trễ), miễn trừ.
 * Sau khi xác nhận, thẻ này chính là "biên nhận": giờ xác nhận do máy chủ ghi và ghi chú (nếu có).
 * `aria-live` để trình đọc màn hình báo ngay khi trạng thái đổi sau lúc bấm xác nhận.
 */
export function DayStatusCard({ today, minutesLeft }: DayStatusCardProps) {
  return (
    <section aria-label="Trạng thái hôm nay" aria-live="polite" className="rounded-lg border border-line bg-surface px-4 py-4 md:px-5">
      <StatusBody today={today} minutesLeft={minutesLeft} />
    </section>
  )
}

function StatusBody({ today, minutesLeft }: DayStatusCardProps) {
  if (today.status === 'exempt') {
    const reason = today.exempt_reason ? EXEMPT_REASON_TEXT[today.exempt_reason] : 'Hôm nay bạn không cần xác nhận.'
    return (
      <div className="flex flex-col gap-2">
        <StatusLabel tone="quiet" icon={<MinusCircleIcon className="size-4" />}>
          Được miễn trừ
        </StatusLabel>
        <p className="max-w-prose text-label text-ink-muted">{reason}</p>
      </div>
    )
  }

  if (today.status === 'on_time' || today.status === 'late') {
    const late = today.status === 'late'
    return (
      <div className="flex flex-col gap-2">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          {late ? (
            <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
              Đã xác nhận · trễ
            </StatusLabel>
          ) : (
            <StatusLabel tone="success" icon={<CheckCircleIcon className="size-4" />}>
              Đã xác nhận · đúng giờ
            </StatusLabel>
          )}
          {today.confirmed_at && (
            <span className="text-label text-ink-muted tabular-nums">
              Lúc {formatClock(today.confirmed_at)} (hạn {formatClock(today.deadline_at)})
            </span>
          )}
        </div>
        {today.note && <p className="max-w-prose whitespace-pre-line text-label text-ink">Ghi chú: {today.note}</p>}
      </div>
    )
  }

  // Chưa xác nhận: theo máy chủ nếu đã quá hạn thì nói thẳng nhưng điềm đạm, và nhắc vẫn xác nhận được.
  const overdue = today.is_overdue || minutesLeft <= 0
  if (overdue) {
    return (
      <div className="flex flex-col gap-2">
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          Chưa xác nhận · đã quá hạn
        </StatusLabel>
        <p className="max-w-prose text-label text-ink-muted">
          Đã quá {formatClock(today.deadline_at)}. Bạn vẫn xác nhận được; hệ thống sẽ ghi nhận là trễ.
        </p>
      </div>
    )
  }

  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
      <StatusLabel tone="quiet" icon={<CircleIcon className="size-4" />}>
        Chưa xác nhận
      </StatusLabel>
      <span className="text-label text-ink-muted tabular-nums">{formatDeadline(today.deadline_at, minutesLeft)}</span>
    </div>
  )
}
