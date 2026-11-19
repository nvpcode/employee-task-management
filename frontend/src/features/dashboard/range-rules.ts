import type { DateRangeRules } from '@/components/ui/DateRangeFilter'

/**
 * Luật khoảng ngày của Tổng quan: bắt buộc đủ hai đầu và tối đa 31 ngày, khớp `MAX_RANGE_DAYS` ở
 * `backend/app/features/reports/rules.py`. Bộ lọc (hiện lỗi) và màn (quyết định có gọi API) dùng chung một luật.
 */
export const DASHBOARD_RANGE_RULES: DateRangeRules = { required: true, maxDays: 31 }
