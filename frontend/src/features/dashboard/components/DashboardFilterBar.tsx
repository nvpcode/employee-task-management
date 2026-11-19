import { DateRangeFilter, describeDateRange, validateDateRange } from '@/components/ui/DateRangeFilter'
import { FilterDisclosure } from '@/components/ui/FilterDisclosure'
import { SelectField } from '@/components/ui/SelectField'
import { todayInBusinessTz } from '@/lib/business-date'

import { DASHBOARD_RANGE_RULES } from '../range-rules'
import type { DashboardFilters, DepartmentOption } from '../types'

interface DashboardFilterBarProps {
  filters: DashboardFilters
  /** null = người dùng không được chọn phòng ban (quản lý chỉ xem nhóm của mình). */
  departments: DepartmentOption[] | null
  onChange: (next: DashboardFilters) => void
}

/** Bộ lọc mặc định của Tổng quan: hôm nay, mọi phòng ban, danh sách "Cần chú ý" ở chế độ mặc định của backend. */
export function defaultDashboardFilters(): DashboardFilters {
  const today = todayInBusinessTz()
  return { from: today, to: today, departmentId: '', status: '' }
}

/** Khoảng ngày đang xem nói bằng chữ, hiện cạnh nút "Bộ lọc" trên điện thoại khi vùng lọc đang đóng. */
function describeRange(from: string, to: string): string {
  // Tổng quan bắt buộc đủ hai đầu, nên thiếu một đầu là chưa dùng được chứ không phải "không giới hạn".
  if (!from || !to) return 'Chưa chọn đủ khoảng ngày'
  return describeDateRange({ from, to })
}

/**
 * Bộ lọc dashboard: khoảng ngày (bộ lọc dùng chung, tối đa 31 ngày) và phòng ban (nếu có quyền). Lọc trạng thái nằm
 * ngay trên danh sách "Cần chú ý" vì chỉ tác động tới danh sách đó và cần số đếm từ dữ liệu đã tải.
 */
export function DashboardFilterBar({ filters, departments, onChange }: DashboardFilterBarProps) {
  const defaults = defaultDashboardFilters()
  // Chỉ đếm những gì người dùng đã đổi khỏi mặc định (hôm nay, mọi phòng ban).
  const activeCount =
    (filters.from !== defaults.from || filters.to !== defaults.to ? 1 : 0) + (filters.departmentId !== '' ? 1 : 0)
  // "Về mặc định" còn trả cả bộ lọc trạng thái của danh sách bên dưới, nên điều kiện hiện rộng hơn `activeCount`.
  const canReset = activeCount > 0 || filters.status !== ''

  return (
    <div role="search" aria-label="Bộ lọc tổng quan">
      <FilterDisclosure
        activeCount={activeCount}
        summary={describeRange(filters.from, filters.to)}
        forceOpen={validateDateRange(filters, DASHBOARD_RANGE_RULES) !== null}
        onReset={canReset ? () => onChange(defaultDashboardFilters()) : undefined}
      >
        <DateRangeFilter
          value={{ from: filters.from, to: filters.to }}
          onChange={(range) => onChange({ ...filters, ...range })}
          {...DASHBOARD_RANGE_RULES}
        >
          {departments && (
            <SelectField
              label="Phòng ban"
              value={filters.departmentId}
              onChange={(event) => onChange({ ...filters, departmentId: event.target.value })}
            >
              <option value="">Tất cả phòng ban</option>
              {departments.map((department) => (
                <option key={department.id} value={department.id}>
                  {department.name}
                </option>
              ))}
            </SelectField>
          )}
        </DateRangeFilter>
      </FilterDisclosure>
    </div>
  )
}
