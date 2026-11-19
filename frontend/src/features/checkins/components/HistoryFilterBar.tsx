import { DateRangeFilter, describeDateRange, validateDateRange } from '@/components/ui/DateRangeFilter'
import { FilterDisclosure } from '@/components/ui/FilterDisclosure'

import { defaultHistoryFilters, HISTORY_QUICK_RANGES, HISTORY_RANGE_RULES } from '../history-range'
import type { HistoryFilters } from '../types'
import { HistoryEmployeeFilter } from './HistoryEmployeeFilter'

interface HistoryFilterBarProps {
  filters: HistoryFilters
  /** true với quản lý/HR/ADMIN: có thêm ô chọn nhân viên. */
  canPickEmployee: boolean
  onChange: (next: HistoryFilters) => void
}

/**
 * Bộ lọc lịch sử: khoảng ngày (bộ lọc dùng chung, có thêm "90 ngày qua") và, nếu có quyền xem nhiều người, nhân viên.
 * Dưới `md` thu gọn sau nút "Bộ lọc (n)" để danh sách không bị đẩy xuống dưới cả màn hình ô nhập.
 */
export function HistoryFilterBar({ filters, canPickEmployee, onChange }: HistoryFilterBarProps) {
  const defaults = defaultHistoryFilters()
  const activeCount =
    (filters.from !== defaults.from || filters.to !== defaults.to ? 1 : 0) + (filters.employeeId !== '' ? 1 : 0)

  return (
    <div role="search" aria-label="Bộ lọc lịch sử xác nhận">
      <FilterDisclosure
        activeCount={activeCount}
        summary={describeDateRange(filters)}
        forceOpen={validateDateRange(filters, HISTORY_RANGE_RULES) !== null}
        onReset={activeCount > 0 ? () => onChange(defaults) : undefined}
      >
        <DateRangeFilter
          value={{ from: filters.from, to: filters.to }}
          onChange={(range) => onChange({ ...filters, ...range })}
          quickRanges={HISTORY_QUICK_RANGES}
          {...HISTORY_RANGE_RULES}
        >
          {canPickEmployee && (
            // Tên nhân viên dài hơn ô ngày nên chiếm hai cột còn lại trên màn rộng.
            <div className="sm:col-span-2">
              <HistoryEmployeeFilter
                value={filters.employeeId}
                onChange={(employeeId) => onChange({ ...filters, employeeId })}
              />
            </div>
          )}
        </DateRangeFilter>
      </FilterDisclosure>
    </div>
  )
}
