import type { Role } from '@/features/auth'

export interface NavItem {
  to: string
  label: string
  /** Vai trò được thấy mục này; undefined ⇒ mọi vai trò. Chỉ để ẩn menu, quyền thật do backend kiểm tra. */
  roles?: readonly Role[]
}

/** Menu điều hướng chính. Thêm trang mới: thêm một dòng ở đây và một route ở `app/router.tsx`. */
export const NAV_ITEMS: readonly NavItem[] = [
  { to: '/', label: 'Hôm nay' },
  { to: '/history', label: 'Lịch sử' },
  { to: '/leaves', label: 'Nghỉ phép' },
  { to: '/dashboard', label: 'Tổng quan', roles: ['ADMIN', 'HR', 'MANAGER'] },
  { to: '/team', label: 'Nhóm hôm nay', roles: ['ADMIN', 'HR', 'MANAGER'] },
  { to: '/tasks', label: 'Công việc', roles: ['ADMIN', 'HR', 'MANAGER'] },
  { to: '/employees', label: 'Nhân viên', roles: ['ADMIN', 'HR', 'MANAGER'] },
  { to: '/departments', label: 'Phòng ban', roles: ['ADMIN', 'HR'] },
  { to: '/settings/calendar', label: 'Lịch & ngày lễ', roles: ['ADMIN', 'HR'] },
  { to: '/notifications', label: 'Nhật ký email', roles: ['ADMIN', 'MANAGER'] },
  { to: '/audit', label: 'Nhật ký hệ thống', roles: ['ADMIN'] },
]
