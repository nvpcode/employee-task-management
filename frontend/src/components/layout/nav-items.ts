import type { Role } from '@/features/auth'

export interface NavItem {
  to: string
  label: string
  /** Vai trò được thấy mục này; undefined ⇒ mọi vai trò. Chỉ để ẩn menu, quyền thật do backend kiểm tra. */
  roles?: readonly Role[]
}

export interface NavGroup {
  /** Nhãn phân vùng điều hướng (hiện ở thanh bên dọc, trình đọc màn hình đọc cả trên điện thoại). */
  label: string
  items: readonly NavItem[]
}

/**
 * Menu điều hướng chính, chia nhóm theo nghiệp vụ để việc hằng ngày không lẫn với quản trị.
 * Thêm trang mới: thêm một dòng vào nhóm phù hợp ở đây và một route ở `app/router.tsx`.
 */
export const NAV_GROUPS: readonly NavGroup[] = [
  {
    label: 'Hằng ngày',
    items: [
      { to: '/', label: 'Hôm nay' },
      { to: '/history', label: 'Lịch sử' },
      { to: '/leaves', label: 'Nghỉ phép' },
    ],
  },
  {
    label: 'Theo dõi',
    items: [
      { to: '/dashboard', label: 'Tổng quan', roles: ['ADMIN', 'HR', 'MANAGER'] },
      { to: '/team', label: 'Nhóm hôm nay', roles: ['ADMIN', 'HR', 'MANAGER'] },
      { to: '/tasks', label: 'Công việc', roles: ['ADMIN', 'HR', 'MANAGER'] },
    ],
  },
  {
    label: 'Quản trị',
    items: [
      { to: '/employees', label: 'Nhân viên', roles: ['ADMIN', 'HR', 'MANAGER'] },
      { to: '/departments', label: 'Phòng ban', roles: ['ADMIN', 'HR'] },
      { to: '/settings/calendar', label: 'Lịch & ngày lễ', roles: ['ADMIN', 'HR'] },
      { to: '/notifications', label: 'Nhật ký email', roles: ['ADMIN', 'MANAGER'] },
      { to: '/audit', label: 'Nhật ký hệ thống', roles: ['ADMIN'] },
    ],
  },
]
