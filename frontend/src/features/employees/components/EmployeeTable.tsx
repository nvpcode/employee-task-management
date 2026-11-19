import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { ROLE_LABELS } from '@/features/auth'

import type { Employee } from '../types'
import type { OrgNames } from '../use-org-names'
import { EditEmployeeButton } from './EditEmployeeButton'

interface EmployeeTableProps {
  employees: Employee[]
  /** Có giá trị (HR/ADMIN) thì hiện thêm cột phòng ban và quản lý. */
  names?: OrgNames
  /** Có giá trị (HR/ADMIN) thì mỗi dòng có nút "Sửa". */
  onEdit?: (employee: Employee) => void
}

/** Bảng nhân viên cho màn hình rộng (từ `md`); trên điện thoại dùng `EmployeeRows`. Email nằm dưới họ tên để bảng đỡ rộng. */
export function EmployeeTable({ employees, names, onEdit }: EmployeeTableProps) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Mã</th>
            <th scope="col" className="px-4 py-3">Họ tên</th>
            <th scope="col" className="px-4 py-3">Vai trò</th>
            {names && <th scope="col" className="px-4 py-3">Phòng ban</th>}
            {names && <th scope="col" className="px-4 py-3">Quản lý</th>}
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            {onEdit && (
              <th scope="col" className="px-4 py-3">
                <span className="sr-only">Thao tác</span>
              </th>
            )}
          </tr>
        </thead>
        <tbody>
          {employees.map((employee) => (
            <tr key={employee.id} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{employee.employee_code}</td>
              <td className="px-4 py-3">
                <p className="font-medium text-ink">{employee.full_name}</p>
                <p className="break-all text-meta text-ink-muted">{employee.email}</p>
              </td>
              <td className="px-4 py-3">{ROLE_LABELS[employee.role]}</td>
              {names && <td className="px-4 py-3 text-ink-muted">{names.departmentName(employee.department_id)}</td>}
              {names && <td className="px-4 py-3 text-ink-muted">{names.managerName(employee.manager_id)}</td>}
              <td className="px-4 py-3">
                <ActiveStateLabel active={employee.status === 'active'} activeText="Đang làm việc" inactiveText="Ngừng hoạt động" />
              </td>
              {onEdit && (
                <td className="px-4 py-2 text-right">
                  <EditEmployeeButton employee={employee} onEdit={onEdit} />
                </td>
              )}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
