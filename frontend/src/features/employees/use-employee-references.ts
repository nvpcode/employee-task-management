import { useDepartments, type Department } from '@/features/departments'
import { useSchedules, type Schedule } from '@/features/schedules'

import { useEmployees } from './hooks'
import type { Employee } from './types'

/** Số bản ghi tối đa lấy một lần (giới hạn trang của backend), đủ cho ô chọn của một công ty nhỏ/vừa. */
const REFERENCE_LIMIT = 100

export interface EmployeeReferences {
  departments: Department[]
  /** Mọi trạng thái, để còn tra được tên quản lý có tài khoản ngừng hoạt động; ô chọn tự lọc lại người đang làm việc. */
  employees: Employee[]
  schedules: Schedule[]
  /** true khi có phòng ban/nhân viên/lịch vượt giới hạn một trang nên ô chọn không liệt kê hết. */
  truncated: boolean
}

/**
 * Dữ liệu cho các ô chọn phòng ban, quản lý, lịch trong form nhân viên. Cùng khóa cache với danh sách khác nên
 * thường không phải tải lại. Chỉ dùng cho HR/ADMIN (backend chặn các nguồn này với vai trò khác).
 */
export function useEmployeeReferences() {
  const departments = useDepartments({ q: '' }, { page: 1, limit: REFERENCE_LIMIT })
  const employees = useEmployees({ q: '', status: '' }, { page: 1, limit: REFERENCE_LIMIT })
  const schedules = useSchedules()
  const queries = [departments, employees, schedules]

  const data: EmployeeReferences | undefined =
    departments.data && employees.data && schedules.data
      ? {
          departments: departments.data.items,
          employees: employees.data.items,
          schedules: schedules.data.items,
          truncated:
            departments.data.total > REFERENCE_LIMIT ||
            employees.data.total > REFERENCE_LIMIT ||
            schedules.data.total > REFERENCE_LIMIT,
        }
      : undefined

  return {
    data,
    isPending: queries.some((query) => query.isPending),
    error: queries.find((query) => query.error)?.error ?? null,
    refetch: () => Promise.all(queries.map((query) => query.refetch())),
  }
}
