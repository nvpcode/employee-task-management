import type { Role } from '@/features/auth'

export type EmploymentStatus = 'active' | 'inactive'

/** Hồ sơ nhân viên trả từ API (khớp `EmployeeOut` ở backend; không bao giờ có mật khẩu). */
export interface Employee {
  id: string
  employee_code: string
  full_name: string
  email: string
  role: Role
  department_id: string | null
  manager_id: string | null
  schedule_id: string | null
  position: string | null
  hire_date: string | null
  status: EmploymentStatus
  must_change_password: boolean
  created_at: string
  updated_at: string
}

/** Bộ lọc danh sách nhân viên. */
export interface EmployeeFilters {
  q: string
  status: EmploymentStatus | ''
}

/** Dữ liệu tạo nhân viên (khớp `EmployeeCreate`); `password` là mật khẩu tạm. */
export interface EmployeeCreateInput {
  employee_code: string
  full_name: string
  email: string
  password: string
  role: Role
  department_id: string | null
  manager_id: string | null
  /** null = dùng lịch mặc định của công ty. */
  schedule_id: string | null
  position: string | null
  /** YYYY-MM-DD. */
  hire_date: string | null
}

/**
 * Cập nhật một phần (khớp `EmployeeUpdate`). Họ tên, email, vai trò, trạng thái không được gửi `null`;
 * các trường tùy chọn còn lại gửi `null` để xóa giá trị.
 */
export interface EmployeeUpdateInput {
  full_name?: string
  email?: string
  role?: Role
  status?: EmploymentStatus
  department_id?: string | null
  manager_id?: string | null
  schedule_id?: string | null
  position?: string | null
  hire_date?: string | null
}
