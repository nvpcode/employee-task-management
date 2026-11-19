import { todayInBusinessTz } from '@/lib/business-date'

/**
 * Khoảng ngày của bộ lọc lịch sử. Tự có hàm cộng ngày thay vì import từ feature dashboard (chỉ được import qua
 * `index.ts` của feature khác, mà đây là chi tiết nội bộ). Tính bằng UTC để không lệch theo múi giờ máy khách.
 */

const DAY_MS = 86_400_000

/** Số ngày mặc định của khoảng xem lịch sử. */
export const DEFAULT_RANGE_DAYS = 30

/** Các lối tắt chọn nhanh: số ngày tính cả hôm nay. */
export const QUICK_RANGES: ReadonlyArray<{ days: number; label: string }> = [
  { days: 7, label: '7 ngày qua' },
  { days: 30, label: '30 ngày qua' },
  { days: 90, label: '90 ngày qua' },
]

/** `addDays('2026-11-18', -6)` → `'2026-11-12'`. */
function addDays(value: string, days: number): string {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(Date.UTC(year, month - 1, day) + days * DAY_MS).toISOString().slice(0, 10)
}

/** Khoảng `days` ngày kết thúc hôm nay (theo giờ nghiệp vụ), tính cả hai đầu. */
export function lastDays(days: number): { from: string; to: string } {
  const today = todayInBusinessTz()
  return { from: addDays(today, -(days - 1)), to: today }
}

/** Lỗi tiếng Việt khi khoảng ngày chưa dùng được; null nếu hợp lệ. Backend vẫn kiểm tra lại. */
export function rangeError(from: string, to: string): string | null {
  if (!from || !to) return 'Hãy chọn cả ngày bắt đầu và ngày kết thúc.'
  if (to < from) return 'Ngày kết thúc không được trước ngày bắt đầu.'
  return null
}
