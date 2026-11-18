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

/** `2026-11-18` → `18/11`. */
export function formatDayMonth(value: string): string {
  return new Intl.DateTimeFormat('vi-VN', { day: '2-digit', month: '2-digit', timeZone: 'UTC' }).format(
    parseBusinessDate(value),
  )
}

/** `2026-11-18` → `Thứ Tư, 18/11/2026`. */
export function formatLongDate(value: string): string {
  return new Intl.DateTimeFormat('vi-VN', {
    weekday: 'long',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: 'UTC',
  }).format(parseBusinessDate(value))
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

/** Thời điểm UTC (ISO) → `18/11 10:30` theo giờ nghiệp vụ. */
export function formatDateTime(iso: string): string {
  const date = new Intl.DateTimeFormat('vi-VN', { day: '2-digit', month: '2-digit', timeZone: BUSINESS_TIMEZONE }).format(
    new Date(iso),
  )
  return `${date} ${formatClock(iso)}`
}
