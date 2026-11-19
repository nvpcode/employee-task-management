import { lastDaysRange, type DateRangeRules, type QuickRange } from '@/components/ui/DateRangeFilter'

import type { HistoryFilters } from './types'

/**
 * Cấu hình khoảng ngày riêng của màn Lịch sử; phần tính ngày và kiểm tra dùng chung ở `components/ui/DateRangeFilter`.
 *
 * Khác các màn theo dõi (Tổng quan, Nhật ký email, Nhật ký hệ thống dùng "Hôm nay / 7 / 30 ngày qua"): Lịch sử là bản
 * ghi dài hạn, thường xem lùi hàng tháng, nên có "90 ngày qua" và bỏ "Hôm nay" (một ngày thì đã có màn "Hôm nay").
 */

/** Số ngày mặc định của khoảng xem lịch sử. */
export const DEFAULT_RANGE_DAYS = 30

export const HISTORY_QUICK_RANGES: ReadonlyArray<QuickRange> = [
  { label: '7 ngày qua', days: 7 },
  { label: '30 ngày qua', days: 30 },
  { label: '90 ngày qua', days: 90 },
]

/** Phải chọn đủ hai đầu; giữ như trước, giao diện không chặn độ dài (backend tự kiểm tra nếu có giới hạn). */
export const HISTORY_RANGE_RULES: DateRangeRules = { required: true }

/** Bộ lọc mặc định của Lịch sử: 30 ngày qua, mọi nhân viên trong phạm vi được xem. */
export function defaultHistoryFilters(): HistoryFilters {
  return { ...lastDaysRange(DEFAULT_RANGE_DAYS), employeeId: '' }
}
