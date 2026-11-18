import { formatDayMonth } from '@/lib/business-date'

import type { DayPart, Leave, LeaveType } from './types'

export const LEAVE_TYPE_LABELS: Record<LeaveType, string> = {
  annual: 'Phép năm',
  sick: 'Nghỉ ốm',
  unpaid: 'Nghỉ không lương',
  other: 'Lý do khác',
}

export const DAY_PART_LABELS: Record<DayPart, string> = {
  full: 'Cả ngày',
  morning: 'Buổi sáng',
  afternoon: 'Buổi chiều',
}

/** "18/11" · "18/11 – 20/11" · "18/11 (buổi sáng)". */
export function formatLeavePeriod(leave: Pick<Leave, 'from_date' | 'to_date' | 'day_part'>): string {
  const from = formatDayMonth(leave.from_date)
  if (leave.day_part !== 'full') return `${from} (${DAY_PART_LABELS[leave.day_part].toLowerCase()})`
  return leave.from_date === leave.to_date ? from : `${from} – ${formatDayMonth(leave.to_date)}`
}
