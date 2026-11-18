import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { ROLE_LABELS } from '@/features/auth'

import type { Employee } from '../types'

/** Bảng nhân viên cho màn hình rộng (từ `md`); trên điện thoại dùng `EmployeeRows`. */
export function EmployeeTable({ employees }: { employees: Employee[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Mã</th>
            <th scope="col" className="px-4 py-3">Họ tên</th>
            <th scope="col" className="px-4 py-3">Email</th>
            <th scope="col" className="px-4 py-3">Vai trò</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
          </tr>
        </thead>
        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{employee.employee_code}</td>
              <td className="px-4 py-3 font-medium text-ink">{employee.full_name}</td>
              <td className="px-4 py-3 text-ink-muted">{employee.email}</td>
              <td className="px-4 py-3">{ROLE_LABELS[employee.role]}</td>
              <td className="px-4 py-3">
                <ActiveStateLabel active={employee.status === 'active'} activeText="Đang làm việc" inactiveText="Đã nghỉ" />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
