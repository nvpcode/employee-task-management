import { todayInBusinessTz } from '@/lib/business-date'

import type { DateRange } from './types'

const DEFAULT_DAYS = 7

/** Cộng/trừ ngày cho chuỗi `YYYY-MM-DD` bằng số học UTC, tránh lệch ngày do múi giờ máy khách. */
export function shiftDate(value: string, days: number): string {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(Date.UTC(year, month - 1, day + days)).toISOString().slice(0, 10)
}

/** Mặc định xem 7 ngày gần nhất (gồm hôm nay, theo giờ nghiệp vụ): đủ thấy lỗi gần đây mà không tải cả lịch sử. */
export function defaultRange(): DateRange {
  const to = todayInBusinessTz()
  return { from: shiftDate(to, -(DEFAULT_DAYS - 1)), to }
}

/** Cả hai đầu đã chọn và không bị ngược. Backend còn giới hạn tối đa 366 ngày. */
export function isRangeValid({ from, to }: DateRange): boolean {
  return from !== '' && to !== '' && from <= to
}
