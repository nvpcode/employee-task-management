import { Navigate, useLocation } from 'react-router-dom'

import { LoginForm, useMe } from '@/features/auth'

/** Trang đăng nhập. Đã có phiên thì chuyển thẳng vào trang đang muốn tới (hoặc trang chủ). */
export function LoginPage() {
  const location = useLocation()
  const { data: me } = useMe()
  const redirectTo = (location.state as { from?: string } | null)?.from ?? '/'

  if (me) return <Navigate to={redirectTo} replace />

  return (
    <main className="flex min-h-full items-center justify-center px-4 py-10">
      <div className="w-full max-w-sm rounded-lg border border-line bg-surface p-6 sm:p-8">
        <h1 className="text-xl font-semibold text-ink">Đăng nhập</h1>
        <p className="mb-6 mt-1 text-sm text-ink-muted">Dùng email công ty và mật khẩu được cấp.</p>
        <LoginForm redirectTo={redirectTo} />
      </div>
    </main>
  )
}
