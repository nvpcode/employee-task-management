import { Outlet } from 'react-router-dom'

import { EmptyState } from '@/components/ui/StatePanels'

import { useCurrentUser } from './hooks'
import type { Role } from './types'

/** Chỉ cho các vai trò được liệt kê vào route con; vai trò khác thấy thông báo không đủ quyền. Backend vẫn kiểm tra lại. */
export function RequireRole({ roles }: { roles: readonly Role[] }) {
  const me = useCurrentUser()
  if (!roles.includes(me.role)) {
    return <EmptyState message="Bạn không có quyền truy cập trang này." />
  }
  return <Outlet />
}
