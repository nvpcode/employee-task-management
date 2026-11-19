import { Button } from '@/components/ui/Button'
import { TextField } from '@/components/ui/TextField'

import { lastDays, QUICK_RANGES } from '../history-range'
import type { HistoryFilters } from '../types'
import { HistoryEmployeeFilter } from './HistoryEmployeeFilter'

interface HistoryFilterBarProps {
  filters: HistoryFilters
  /** true với quản lý/HR/ADMIN: có thêm ô chọn nhân viên. */
  canPickEmployee: boolean
  rangeError: string | null
  onChange: (next: HistoryFilters) => void
}

/** Bộ lọc lịch sử: khoảng ngày (kèm lối tắt) và, nếu có quyền xem nhiều người, nhân viên. */
export function HistoryFilterBar({ filters, canPickEmployee, rangeError, onChange }: HistoryFilterBarProps) {
  return (
    <div className="flex flex-col gap-3" role="search" aria-label="Bộ lọc lịch sử xác nhận">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Chọn nhanh khoảng ngày">
        {QUICK_RANGES.map((range) => (
          <Button key={range.days} variant="secondary" onClick={() => onChange({ ...filters, ...lastDays(range.days) })}>
            {range.label}
          </Button>
        ))}
      </div>
      <div className={`grid gap-3 sm:grid-cols-2 ${canPickEmployee ? 'lg:grid-cols-3' : ''}`}>
        <TextField
          label="Từ ngày"
          type="date"
          value={filters.from}
          onChange={(event) => onChange({ ...filters, from: event.target.value })}
        />
        <TextField
          label="Đến ngày"
          type="date"
          value={filters.to}
          error={rangeError ?? undefined}
          onChange={(event) => onChange({ ...filters, to: event.target.value })}
        />
        {canPickEmployee && (
          <HistoryEmployeeFilter
            value={filters.employeeId}
            onChange={(employeeId) => onChange({ ...filters, employeeId })}
          />
        )}
      </div>
    </div>
  )
}
