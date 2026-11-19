/** Khoảng ngày cho bộ lọc dashboard. Ngày dạng `YYYY-MM-DD`, tính bằng UTC để không lệch theo múi giờ máy khách. */

/** Khớp giới hạn của backend (`MAX_RANGE_DAYS` ở `features/reports/rules.py`). */
export const MAX_RANGE_DAYS = 31

const DAY_MS = 86_400_000

function toUtcMs(value: string): number {
  const [year, month, day] = value.split('-').map(Number)
  return Date.UTC(year, month - 1, day)
}

/** Cộng/trừ số ngày: `addDays('2026-11-18', -6)` → `'2026-11-12'`. */
export function addDays(value: string, days: number): string {
  return new Date(toUtcMs(value) + days * DAY_MS).toISOString().slice(0, 10)
}

/** Số ngày trong khoảng, tính cả hai đầu; ngày thiếu hoặc sai thứ tự trả 0. */
export function countDays(from: string, to: string): number {
  if (!from || !to) return 0
  const days = Math.round((toUtcMs(to) - toUtcMs(from)) / DAY_MS) + 1
  return days > 0 ? days : 0
}

/** Thông báo lỗi tiếng Việt khi khoảng ngày không hợp lệ; null nếu hợp lệ. Chỉ để chặn sớm, backend vẫn kiểm tra lại. */
export function validateRange(from: string, to: string): string | null {
  if (!from || !to) return 'Hãy chọn ngày bắt đầu và ngày kết thúc.'
  if (to < from) return 'Ngày kết thúc không được trước ngày bắt đầu.'
  if (countDays(from, to) > MAX_RANGE_DAYS) return `Chỉ xem được tối đa ${MAX_RANGE_DAYS} ngày mỗi lần.`
  return null
}
