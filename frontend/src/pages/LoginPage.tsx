import { Navigate, useLocation } from 'react-router-dom'

import { Brand } from '@/components/layout/Brand'
import { LoginForm, useMe } from '@/features/auth'

/** Trang đăng nhập. Đã có phiên thì chuyển thẳng vào trang đang muốn tới (hoặc trang chủ). */
export function LoginPage() {
  const location = useLocation()
  const { data: me } = useMe()
  const redirectTo = (location.state as { from?: string } | null)?.from ?? '/'

  if (me) return <Navigate to={redirectTo} replace />

  return (
    <main className="flex min-h-full flex-col items-center px-4 py-10 md:justify-center">
      <div className="w-full max-w-sm">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          <h1 className="text-title font-semibold text-ink">Đăng nhập</h1>
          <p className="mb-6 mt-1 text-label text-ink-muted">Dùng email công ty và mật khẩu được cấp.</p>
          <LoginForm redirectTo={redirectTo} />
        </div>
        <p className="mt-4 text-meta text-ink-muted">
          Quên mật khẩu hoặc chưa có tài khoản? Liên hệ bộ phận Nhân sự hoặc quản trị viên.
        </p>
      </div>
    </main>
  )
}
