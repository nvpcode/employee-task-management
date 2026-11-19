import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'

import { Button } from '@/components/ui/Button'

import type { Department } from '../types'

/** Danh sách phòng ban cho điện thoại: mỗi phòng một hàng đủ mã, tên và trạng thái (không bị cắt cột như bảng). */
export function DepartmentRows({
  departments,
  onEdit,
}: {
  departments: Department[]
  onEdit: (department: Department) => void
}) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {departments.map((department) => (
        <li key={department.id} className="flex flex-col gap-3 px-4 py-3.5">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="font-medium text-ink">{department.name}</p>
              <p className="text-meta tabular-nums text-ink-muted">{department.code}</p>
            </div>
            <ActiveStateLabel active={department.is_active} activeText="Đang hoạt động" inactiveText="Đã lưu trữ" />
          </div>
          <div>
            <Button variant="secondary" aria-label={`Sửa phòng ban ${department.name}`} onClick={() => onEdit(department)}>
              Sửa
            </Button>
          </div>
        </li>
      ))}
    </ul>
  )
}
