import { useEmployees } from '@/features/employees'

/** Số nhân viên tối đa lấy một lần (giới hạn trang của backend). */
const MAX_OPTIONS = 100

/**
 * Danh sách nhân viên để chọn làm bộ lọc lịch sử. Lấy từ danh sách nhân viên trong phạm vi người xem (backend đã giới
 * hạn: quản lý chỉ thấy nhóm trực tiếp). Lấy cả tài khoản ngừng hoạt động vì họ vẫn còn bản ghi lịch sử cần tra cứu.
 */
export function useHistoryEmployees() {
  const employees = useEmployees({ q: '', status: '' }, { page: 1, limit: MAX_OPTIONS })
  const options = [...(employees.data?.items ?? [])]
    .map((employee) => ({ id: employee.id, label: `${employee.full_name} · ${employee.employee_code}` }))
    .sort((a, b) => a.label.localeCompare(b.label, 'vi'))

  return {
    options,
    isPending: employees.isPending,
    error: employees.error,
    /** true khi còn nhân viên chưa tải về do vượt giới hạn một trang. */
    truncated: (employees.data?.total ?? 0) > MAX_OPTIONS,
  }
}
