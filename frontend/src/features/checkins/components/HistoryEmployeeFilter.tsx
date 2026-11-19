import { SelectField } from '@/components/ui/SelectField'

import { useHistoryEmployees } from '../use-history-employees'

interface HistoryEmployeeFilterProps {
  value: string
  onChange: (employeeId: string) => void
}

/** Ô chọn nhân viên cho người xem được nhiều người (quản lý/HR/ADMIN). Nhân viên thường không có ô này. */
export function HistoryEmployeeFilter({ value, onChange }: HistoryEmployeeFilterProps) {
  const { options, isPending, error, truncated } = useHistoryEmployees()

  return (
    <div className="flex flex-col gap-1.5">
      <SelectField label="Nhân viên" value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">{isPending ? 'Đang tải danh sách…' : 'Tất cả nhân viên'}</option>
        {options.map((option) => (
          <option key={option.id} value={option.id}>
            {option.label}
          </option>
        ))}
      </SelectField>
      {error !== null && error !== undefined && (
        <p role="alert" className="text-meta text-danger">
          Chưa tải được danh sách nhân viên. Bạn vẫn xem được lịch sử của tất cả.
        </p>
      )}
      {truncated && (
        <p className="text-meta text-ink-muted">Chỉ liệt kê 100 nhân viên đầu tiên theo tên trong danh sách chọn.</p>
      )}
    </div>
  )
}
