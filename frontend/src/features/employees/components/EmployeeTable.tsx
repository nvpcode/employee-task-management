import { Badge } from '@/components/ui/Badge'
import { ROLE_LABELS } from '@/features/auth'

import type { Employee } from '../types'

/** Bảng nhân viên (chỉ hiển thị; dữ liệu và phân trang do `EmployeeListView` quản lý). */
export function EmployeeTable({ employees }: { employees: Employee[] }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-line bg-surface">
      <table className="w-full min-w-[640px] text-left text-sm">
        <thead className="border-b border-line text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3 font-medium">Mã</th>
            <th scope="col" className="px-4 py-3 font-medium">Họ tên</th>
            <th scope="col" className="px-4 py-3 font-medium">Email</th>
            <th scope="col" className="px-4 py-3 font-medium">Vai trò</th>
            <th scope="col" className="px-4 py-3 font-medium">Trạng thái</th>
          </tr>
        </thead>
        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id} className="border-b border-line last:border-b-0">
              <td className="px-4 py-3 text-ink-muted">{employee.employee_code}</td>
              <td className="px-4 py-3 font-medium text-ink">{employee.full_name}</td>
              <td className="px-4 py-3 text-ink-muted">{employee.email}</td>
              <td className="px-4 py-3">{ROLE_LABELS[employee.role]}</td>
              <td className="px-4 py-3">
                <Badge tone={employee.status === 'active' ? 'success' : 'neutral'}>
                  {employee.status === 'active' ? 'Đang làm việc' : 'Đã nghỉ'}
                </Badge>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
