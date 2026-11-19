import { useCurrentUser } from '@/features/auth'
import { useEmployees } from '@/features/employees'

import type { TaskAssignee } from './types'

/** Số nhân viên tối đa lấy một lần (giới hạn trang của backend). */
const MAX_OPTIONS = 100

/**
 * Danh sách người có thể chọn làm người phụ trách/bộ lọc. Dữ liệu lấy từ danh sách nhân viên trong phạm vi của
 * người dùng (backend đã giới hạn: quản lý chỉ thấy nhóm trực tiếp), chỉ người đang làm việc. Thêm chính người dùng
 * vì quản lý được giao việc cho bản thân nhưng danh sách nhóm có thể không chứa họ.
 */
export function useAssigneeOptions() {
  const me = useCurrentUser()
  const employees = useEmployees({ q: '', status: 'active' }, { page: 1, limit: MAX_OPTIONS })

  const byId = new Map<string, TaskAssignee>()
  byId.set(me.id, { id: me.id, full_name: me.full_name })
  for (const employee of employees.data?.items ?? []) {
    byId.set(employee.id, { id: employee.id, full_name: employee.full_name })
  }
  const options = [...byId.values()].sort((a, b) => a.full_name.localeCompare(b.full_name, 'vi'))

  return {
    options,
    isPending: employees.isPending,
    error: employees.error,
    refetch: employees.refetch,
    /** true khi còn nhân viên chưa tải về do vượt giới hạn một trang. */
    truncated: (employees.data?.total ?? 0) > MAX_OPTIONS,
  }
}
