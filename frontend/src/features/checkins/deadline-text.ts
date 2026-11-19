import { formatClock } from '@/lib/business-date'

import type { ExemptReason } from './types'

/** Thời gian còn lại tới hạn, nói bằng giờ/phút (không đếm giây). Gọi khi `minutes > 0`. */
export function formatTimeLeft(minutes: number): string {
  if (minutes < 1) return 'còn dưới 1 phút'
  if (minutes < 60) return `còn ${minutes} phút`
  const hours = Math.floor(minutes / 60)
  const rest = minutes % 60
  return rest === 0 ? `còn ${hours} giờ` : `còn ${hours} giờ ${rest} phút`
}

/** "Hạn 09:00 · còn 25 phút" khi còn hạn; "Hạn 09:00" khi đã qua. */
export function formatDeadline(deadlineAt: string, minutesLeft: number): string {
  const base = `Hạn ${formatClock(deadlineAt)}`
  return minutesLeft > 0 ? `${base} · ${formatTimeLeft(minutesLeft)}` : base
}

/** Lý do miễn trừ dạng ngắn cho danh sách nhóm. */
export const EXEMPT_REASON_LABEL: Record<ExemptReason, string> = {
  inactive: 'tài khoản ngừng hoạt động',
  holiday: 'ngày lễ',
  not_working_day: 'không làm việc',
  leave: 'nghỉ phép',
}

export const EXEMPT_REASON_TEXT: Record<ExemptReason, string> = {
  inactive: 'Tài khoản của bạn đang ngừng hoạt động nên không cần xác nhận.',
  holiday: 'Hôm nay là ngày nghỉ lễ của công ty nên bạn không cần xác nhận.',
  not_working_day: 'Hôm nay không phải ngày làm việc theo lịch của bạn nên bạn không cần xác nhận.',
  leave: 'Bạn đang nghỉ phép đã được duyệt nên không cần xác nhận.',
}
