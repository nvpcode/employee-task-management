/** Nhãn thứ trong tuần theo ISO (1 = Thứ Hai ... 7 = Chủ Nhật): tên đầy đủ và dạng ngắn. */
export const WEEKDAYS: ReadonlyArray<{ value: number; long: string; short: string }> = [
  { value: 1, long: 'Thứ Hai', short: 'T2' },
  { value: 2, long: 'Thứ Ba', short: 'T3' },
  { value: 3, long: 'Thứ Tư', short: 'T4' },
  { value: 4, long: 'Thứ Năm', short: 'T5' },
  { value: 5, long: 'Thứ Sáu', short: 'T6' },
  { value: 6, long: 'Thứ Bảy', short: 'T7' },
  { value: 7, long: 'Chủ Nhật', short: 'CN' },
]

/** Múi giờ gợi ý trong form; giá trị khác đã lưu trong lịch vẫn được giữ nguyên khi sửa. */
export const TIMEZONE_OPTIONS = ['Asia/Ho_Chi_Minh', 'Asia/Bangkok', 'Asia/Singapore', 'UTC'] as const

/**
 * Nhãn dễ hiểu cho các múi giờ gợi ý: người dùng HR/quản lý không cần đọc mã IANA như `Asia/Ho_Chi_Minh`.
 * Cả ba múi châu Á đều UTC+7 hoặc UTC+8 cố định (không đổi giờ mùa hè) nên ghi độ lệch thẳng vào nhãn là an toàn.
 */
const TIMEZONE_LABELS: Record<(typeof TIMEZONE_OPTIONS)[number], string> = {
  'Asia/Ho_Chi_Minh': 'Giờ Việt Nam (UTC+7)',
  'Asia/Bangkok': 'Giờ Bangkok (UTC+7)',
  'Asia/Singapore': 'Giờ Singapore (UTC+8)',
  UTC: 'Giờ quốc tế (UTC)',
}

/** Nhãn hiển thị của một múi giờ; múi giờ ngoài danh sách gợi ý (dữ liệu cũ) thì giữ nguyên chuỗi gốc. */
export function formatTimezone(zone: string): string {
  return zone in TIMEZONE_LABELS ? TIMEZONE_LABELS[zone as keyof typeof TIMEZONE_LABELS] : zone
}

export const DEFAULT_TIMEZONE = 'Asia/Ho_Chi_Minh'
export const DEFAULT_DEADLINE = '09:00'

function longName(day: number): string {
  return WEEKDAYS.find((item) => item.value === day)?.long ?? String(day)
}

function shortName(day: number): string {
  return WEEKDAYS.find((item) => item.value === day)?.short ?? String(day)
}

/** `[1,2,3,4,5]` → `Thứ Hai đến Thứ Sáu`; ngày rời rạc thì liệt kê dạng ngắn (`T2, T4, CN`). */
export function formatWeekdays(days: number[]): string {
  const sorted = [...days].sort((a, b) => a - b)
  const contiguous = sorted.every((day, index) => index === 0 || day === sorted[index - 1] + 1)
  if (sorted.length >= 3 && contiguous) return `${longName(sorted[0])} đến ${longName(sorted[sorted.length - 1])}`
  return sorted.map(shortName).join(', ')
}
