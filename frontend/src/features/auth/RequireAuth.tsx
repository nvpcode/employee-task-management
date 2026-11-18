import { Navigate, Outlet, useLocation } from 'react-router-dom'

import { ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useMe } from './hooks'

const CHANGE_PASSWORD_PATH = '/change-password'

/**
 * Chặn các route cần đăng nhập.
 * - Chưa đăng nhập ⇒ chuyển tới /login (nhớ trang đang vào để quay lại).
 * - Còn mật khẩu tạm ⇒ ép sang trang đổi mật khẩu (backend cũng chặn, đây là phía trải nghiệm).
 */
export function RequireAuth() {
  const location = useLocation()
  const { data: me, error, isPending, refetch } = useMe()

  if (isPending) return <LoadingState />

  if (error) {
    if (error instanceof ApiError && error.isUnauthenticated) {
      return <Navigate to="/login" replace state={{ from: location.pathname }} />
    }
    return <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
  }

  if (!me) return <LoadingState />

  if (me.must_change_password && location.pathname !== CHANGE_PASSWORD_PATH) {
    return <Navigate to={CHANGE_PASSWORD_PATH} replace />
  }
  return <Outlet />
}
