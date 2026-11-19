import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'

import { Button } from '@/components/ui/Button'

import type { Department } from '../types'

/** Bảng phòng ban cho màn hình rộng (từ `md`); trên điện thoại dùng `DepartmentRows`. */
export function DepartmentTable({
  departments,
  onEdit,
}: {
  departments: Department[]
  onEdit: (department: Department) => void
}) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Mã</th>
            <th scope="col" className="px-4 py-3">Tên phòng ban</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">
              <span className="sr-only">Thao tác</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {departments.map((department) => (
            <tr key={department.id} className="border-b border-line last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{department.code}</td>
              <td className="px-4 py-3 font-medium text-ink">{department.name}</td>
              <td className="px-4 py-3">
                <ActiveStateLabel active={department.is_active} activeText="Đang hoạt động" inactiveText="Đã lưu trữ" />
              </td>
              <td className="px-4 py-2 text-right">
                <Button variant="secondary" aria-label={`Sửa phòng ban ${department.name}`} onClick={() => onEdit(department)}>
                  Sửa
                </Button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
