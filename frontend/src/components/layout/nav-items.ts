import type { Role } from '@/features/auth'

export interface NavItem {
  to: string
  label: string
  /** Vai trò được thấy mục này; undefined ⇒ mọi vai trò. Chỉ để ẩn menu, quyền thật do backend kiểm tra. */
  roles?: readonly Role[]
}

/** Menu điều hướng chính. Thêm trang mới: thêm một dòng ở đây và một route ở `app/router.tsx`. */
export const NAV_ITEMS: readonly NavItem[] = [
  { to: '/', label: 'Tổng quan' },
  { to: '/employees', label: 'Nhân viên', roles: ['ADMIN', 'HR', 'MANAGER'] },
  { to: '/departments', label: 'Phòng ban', roles: ['ADMIN', 'HR'] },
]
