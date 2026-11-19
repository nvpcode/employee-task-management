/**
 * Định dạng ngày/giờ nghiệp vụ. Máy chủ trả ngày dạng `YYYY-MM-DD` (không múi giờ) và thời điểm dạng UTC; giao diện
 * luôn hiển thị theo `Asia/Ho_Chi_Minh` để mọi người thấy cùng một mốc 09:00 bất kể múi giờ máy tính.
 */

export const BUSINESS_TIMEZONE = 'Asia/Ho_Chi_Minh'

/** Tách `YYYY-MM-DD` thành Date UTC lúc 00:00 để định dạng không bị lệch ngày theo múi giờ máy khách. */
function parseBusinessDate(value: string): Date {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(Date.UTC(year, month - 1, day))
}

/**
 * Ghép `dd/mm` từ các phần ngày/tháng của Intl thay vì dùng thẳng `format()`: dữ liệu CLDR tiếng Việt định dạng
 * "ngày + tháng 2 chữ số" thành `19-11` (gạch nối), lệch với `dd/mm/yyyy` ở các chỗ khác. Lấy phần qua
 * `formatToParts` vẫn giữ đúng múi giờ, chỉ tự chọn dấu phân cách.
 */
function formatDayMonthParts(date: Date, timeZone: string): string {
  const parts = new Intl.DateTimeFormat('vi-VN', { day: '2-digit', month: '2-digit', timeZone }).formatToParts(date)
  const day = parts.find((part) => part.type === 'day')?.value ?? ''
  const month = parts.find((part) => part.type === 'month')?.value ?? ''
  return `${day}/${month}`
}

/** `2026-11-18` → `18/11`. */
export function formatDayMonth(value: string): string {
  return formatDayMonthParts(parseBusinessDate(value), 'UTC')
}

/** `2026-11-18` → `Thứ Tư, 18/11/2026`. */
export function formatLongDate(value: string): string {
  const date = parseBusinessDate(value)
  // Cùng lý do với `formatDayMonthParts`: tự ghép để dấu phân cách luôn là "/" dù dữ liệu Intl của trình duyệt khác nhau.
  const weekday = new Intl.DateTimeFormat('vi-VN', { weekday: 'long', timeZone: 'UTC' }).format(date)
  return `${weekday}, ${formatDayMonthParts(date, 'UTC')}/${date.getUTCFullYear()}`
}

/** Thời điểm UTC (ISO) → `08:42` theo giờ nghiệp vụ. */
export function formatClock(iso: string): string {
  return new Intl.DateTimeFormat('vi-VN', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
    timeZone: BUSINESS_TIMEZONE,
  }).format(new Date(iso))
}

/** Ngày hôm nay (`YYYY-MM-DD`) theo giờ nghiệp vụ, dùng cho so sánh ngày phía giao diện (gợi ý, ẩn nút). Quyết định thật do máy chủ. */
export function todayInBusinessTz(): string {
  return new Intl.DateTimeFormat('sv-SE', { timeZone: BUSINESS_TIMEZONE }).format(new Date())
}

/**
 * Cộng/trừ số ngày cho chuỗi `YYYY-MM-DD`: `addDays('2026-11-18', -6)` → `'2026-11-12'`. Tính bằng số học UTC trên
 * ngày thuần (không giờ) nên không lệch ngày theo múi giờ máy khách hay ngày đổi giờ mùa hè. Dùng chung cho mọi bộ lọc
 * khoảng ngày thay vì mỗi feature tự viết một bản.
 */
export function addDays(value: string, days: number): string {
  const [year, month, day] = value.split('-').map(Number)
  return new Date(Date.UTC(year, month - 1, day + days)).toISOString().slice(0, 10)
}

/** Thời điểm UTC (ISO) → `18/11 10:30` theo giờ nghiệp vụ. */
export function formatDateTime(iso: string): string {
  return `${formatDayMonthParts(new Date(iso), BUSINESS_TIMEZONE)} ${formatClock(iso)}`
}
