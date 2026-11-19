import { useDepartments } from '@/features/departments'

import { useEmployees } from './hooks'

const LIMIT = 100

export interface OrgNames {
  departmentName: (id: string | null) => string
  managerName: (id: string | null) => string
}

const NONE = '—'

/**
 * Tra tên phòng ban và quản lý trực tiếp cho cột trong danh sách. Chỉ gọi khi `enabled` (HR/ADMIN): MANAGER không có
 * quyền xem phòng ban, và cột này vô nghĩa với họ vì cả nhóm cùng một quản lý. Id không tra được (vượt giới hạn
 * một trang) hiện gạch ngang thay vì id thô.
 */
export function useOrgNames(enabled: boolean): OrgNames {
  const departments = useDepartments({ q: '' }, { page: 1, limit: LIMIT }, enabled)
  const employees = useEmployees({ q: '', status: '' }, { page: 1, limit: LIMIT }, enabled)

  const departmentById = new Map((departments.data?.items ?? []).map((item) => [item.id, item.name]))
  const employeeById = new Map((employees.data?.items ?? []).map((item) => [item.id, item.full_name]))

  return {
    departmentName: (id) => (id ? (departmentById.get(id) ?? NONE) : NONE),
    managerName: (id) => (id ? (employeeById.get(id) ?? NONE) : NONE),
  }
}
