import type { Role } from './types'

/** Nhãn tiếng Việt hiển thị cho từng vai trò. */
export const ROLE_LABELS: Record<Role, string> = {
  ADMIN: 'Quản trị viên',
  HR: 'Nhân sự',
  MANAGER: 'Quản lý',
  EMPLOYEE: 'Nhân viên',
}
