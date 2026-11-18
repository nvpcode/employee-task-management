import { formatDayMonth } from '@/lib/business-date'

import { useLeavePreview } from '../hooks'
import type { DayPart } from '../types'

const SKIP_REASON = { not_working_day: 'ngày nghỉ hằng tuần', holiday: 'ngày lễ' } as const

function formatDays(days: number): string {
  return Number.isInteger(days) ? String(days) : days.toLocaleString('vi-VN')
}

/**
 * Dòng xem trước dưới ô chọn ngày: "3 ngày làm việc (bỏ qua 21/11 ngày nghỉ hằng tuần, …)". Người dùng tự kiểm tra
 * trước khi gửi; nếu không có ngày làm việc nào thì báo luôn, vì đơn như vậy sẽ bị từ chối.
 */
export function LeavePreviewLine({ from, to, dayPart }: { from: string; to: string; dayPart: DayPart }) {
  const { data, isFetching, isError } = useLeavePreview(from, to, dayPart)
  if (!from || !to || to < from) return null
  if (isError) return <p className="text-meta text-ink-muted">Chưa tính được số ngày làm việc; bạn vẫn gửi đơn được.</p>
  if (!data) return <p className="text-meta text-ink-muted">Đang tính số ngày làm việc…</p>

  const skipped = data.skipped.map((day) => `${formatDayMonth(day.date)} ${SKIP_REASON[day.reason]}`).join(', ')
  const none = data.working_days === 0
  return (
    <p
      role="status"
      aria-busy={isFetching || undefined}
      className={`text-label ${none ? 'font-medium text-danger' : 'text-ink'}`}
    >
      {none
        ? 'Khoảng ngày này không có ngày làm việc nào nên không thể gửi đơn.'
        : `Trừ ${formatDays(data.working_days)} ngày làm việc`}
      {skipped && <span className="text-ink-muted"> · bỏ qua {skipped}</span>}
    </p>
  )
}
