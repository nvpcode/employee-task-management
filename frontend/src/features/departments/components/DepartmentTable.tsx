import { Badge } from '@/components/ui/Badge'

import type { Department } from '../types'

/** Bảng phòng ban (chỉ hiển thị; dữ liệu do `DepartmentListView` quản lý). */
export function DepartmentTable({ departments }: { departments: Department[] }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-line bg-surface">
      <table className="w-full min-w-[480px] text-left text-sm">
        <thead className="border-b border-line text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3 font-medium">Mã</th>
            <th scope="col" className="px-4 py-3 font-medium">Tên phòng ban</th>
            <th scope="col" className="px-4 py-3 font-medium">Trạng thái</th>
          </tr>
        </thead>
        <tbody>
          {departments.map((department) => (
            <tr key={department.id} className="border-b border-line last:border-b-0">
              <td className="px-4 py-3 text-ink-muted">{department.code}</td>
              <td className="px-4 py-3 font-medium text-ink">{department.name}</td>
              <td className="px-4 py-3">
                <Badge tone={department.is_active ? 'success' : 'neutral'}>
                  {department.is_active ? 'Đang hoạt động' : 'Đã lưu trữ'}
                </Badge>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
