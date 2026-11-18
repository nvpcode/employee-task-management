import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { ROLE_LABELS } from '@/features/auth'

import type { Employee } from '../types'

/**
 * Danh sách nhân viên cho điện thoại: mỗi người một hàng gồm đủ họ tên, mã · vai trò, email và trạng thái,
 * thay cho bảng nhiều cột (bảng bị cắt mất cột trên màn hình hẹp). Dùng từ dưới `md`; từ `md` trở lên dùng `EmployeeTable`.
 */
export function EmployeeRows({ employees }: { employees: Employee[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {employees.map((employee) => (
        <li key={employee.id} className="flex items-start justify-between gap-3 px-4 py-3.5">
          <div className="min-w-0">
            <p className="font-medium text-ink">{employee.full_name}</p>
            <p className="text-meta text-ink-muted">
              <span className="tabular-nums">{employee.employee_code}</span> · {ROLE_LABELS[employee.role]}
            </p>
            <p className="break-all text-meta text-ink-muted">{employee.email}</p>
          </div>
          <ActiveStateLabel active={employee.status === 'active'} activeText="Đang làm việc" inactiveText="Đã nghỉ" />
        </li>
      ))}
    </ul>
  )
}
