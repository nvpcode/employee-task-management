/** Vai trò người dùng; khớp `backend/app/core/roles.py`. */
export type Role = 'ADMIN' | 'HR' | 'MANAGER' | 'EMPLOYEE'

/** Thông tin phiên của người đang đăng nhập (`GET /auth/me`). */
export interface Me {
  id: string
  employee_code: string
  full_name: string
  email: string
  role: Role
  department_id: string | null
  /** true ⇒ phải đổi mật khẩu tạm trước khi dùng các chức năng khác. */
  must_change_password: boolean
}

export interface LoginPayload {
  email: string
  password: string
}

export interface ForgotPasswordPayload {
  email: string
}

export interface ResetPasswordPayload {
  token: string
  new_password: string
}

/** Kết quả kiểm tra liên kết đặt lại; backend cố ý không cho biết lý do khi `valid` là false. */
export interface VerifyResetTokenResult {
  valid: boolean
}

export interface ChangePasswordPayload {
  current_password: string
  new_password: string
}
