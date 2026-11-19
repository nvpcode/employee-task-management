import { SelectField } from '@/components/ui/SelectField'

import type { EmployeeReferences } from '../use-employee-references'

interface EmployeeReferenceFieldsProps {
  references: EmployeeReferences
  departmentId: string
  managerId: string
  scheduleId: string
  /** Id của nhân viên đang sửa: loại khỏi danh sách quản lý (không ai là quản lý của chính mình). */
  selfId?: string
  onChange: (field: 'department_id' | 'manager_id' | 'schedule_id', value: string) => void
}

/** Ba ô chọn tham chiếu: phòng ban, quản lý trực tiếp, lịch làm việc riêng. */
export function EmployeeReferenceFields({
  references,
  departmentId,
  managerId,
  scheduleId,
  selfId,
  onChange,
}: EmployeeReferenceFieldsProps) {
  // Backend chỉ nhận phòng ban/lịch/quản lý còn hoạt động. Giá trị đang gán mà đã ngừng vẫn được liệt kê (kèm chú thích)
  // để ô chọn không lặng lẽ đổi sang "Không chọn"; muốn giữ nguyên thì không gửi trường đó (xem `buildUpdatePatch`).
  const departments = references.departments.filter((item) => item.is_active || item.id === departmentId)
  const schedules = references.schedules.filter((item) => item.is_active || item.id === scheduleId)
  const managers = references.employees.filter(
    (item) => item.id !== selfId && (item.status === 'active' || item.id === managerId),
  )

  return (
    <>
      <SelectField label="Phòng ban" value={departmentId} onChange={(event) => onChange('department_id', event.target.value)}>
        <option value="">Chưa xếp phòng ban</option>
        {departments.map((item) => (
          <option key={item.id} value={item.id}>
            {item.name} ({item.code}){item.is_active ? '' : ' - đã lưu trữ'}
          </option>
        ))}
      </SelectField>

      <SelectField label="Quản lý trực tiếp" value={managerId} onChange={(event) => onChange('manager_id', event.target.value)}>
        <option value="">Không có quản lý</option>
        {managers.map((item) => (
          <option key={item.id} value={item.id}>
            {item.full_name} ({item.employee_code}){item.status === 'active' ? '' : ' - ngừng hoạt động'}
          </option>
        ))}
      </SelectField>

      <SelectField label="Lịch làm việc riêng" value={scheduleId} onChange={(event) => onChange('schedule_id', event.target.value)}>
        <option value="">Dùng lịch mặc định của công ty</option>
        {schedules.map((item) => (
          <option key={item.id} value={item.id}>
            {item.name}
            {item.is_active ? '' : ' - đã ngừng dùng'}
          </option>
        ))}
      </SelectField>
    </>
  )
}
