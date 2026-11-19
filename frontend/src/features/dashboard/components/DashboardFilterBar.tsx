import { Button } from '@/components/ui/Button'
import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'
import { todayInBusinessTz } from '@/lib/business-date'

import { addDays } from '../date-range'
import type { CheckinStatus, DashboardFilters, DepartmentOption } from '../types'

const STATUS_OPTIONS: ReadonlyArray<{ value: CheckinStatus | ''; label: string }> = [
  { value: '', label: 'Chưa xác nhận và trễ' },
  { value: 'not_checked_in', label: 'Chỉ chưa xác nhận' },
  { value: 'late', label: 'Chỉ trễ' },
  { value: 'on_time', label: 'Đúng giờ' },
  { value: 'exempt', label: 'Miễn trừ' },
]

interface DashboardFilterBarProps {
  filters: DashboardFilters
  /** null = người dùng không được chọn phòng ban (quản lý chỉ xem nhóm của mình). */
  departments: DepartmentOption[] | null
  rangeError: string | null
  onChange: (next: DashboardFilters) => void
}

/** Bộ lọc dashboard: khoảng ngày (kèm lối tắt), phòng ban (nếu có quyền) và trạng thái cho danh sách cần chú ý. */
export function DashboardFilterBar({ filters, departments, rangeError, onChange }: DashboardFilterBarProps) {
  function setRange(daysBack: number) {
    const today = todayInBusinessTz()
    onChange({ ...filters, from: addDays(today, -daysBack), to: today })
  }

  return (
    <div className="flex flex-col gap-3" role="search" aria-label="Bộ lọc tổng quan">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Chọn nhanh khoảng ngày">
        <Button variant="secondary" onClick={() => setRange(0)}>Hôm nay</Button>
        <Button variant="secondary" onClick={() => setRange(6)}>7 ngày qua</Button>
        <Button variant="secondary" onClick={() => setRange(29)}>30 ngày qua</Button>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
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
        <SelectField
          label="Danh sách cần chú ý"
          value={filters.status}
          onChange={(event) => onChange({ ...filters, status: event.target.value as CheckinStatus | '' })}
        >
          {STATUS_OPTIONS.map((option) => (
            <option key={option.value || 'default'} value={option.value}>
              {option.label}
            </option>
          ))}
        </SelectField>
      </div>
    </div>
  )
}
