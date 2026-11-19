import { Navigate, useLocation } from 'react-router-dom'

import { Brand } from '@/components/layout/Brand'
import { CheckCircleIcon } from '@/components/ui/icons'
import { LoginForm, useMe } from '@/features/auth'

/** Trang đăng nhập. Đã có phiên thì chuyển thẳng vào trang đang muốn tới (hoặc trang chủ). */
export function LoginPage() {
  const location = useLocation()
  const { data: me } = useMe()
  const state = location.state as { from?: string; notice?: string } | null
  const redirectTo = state?.from ?? '/'
  // Chuyển từ trang đặt lại mật khẩu sang: báo đã xong và nhắc đăng nhập bằng mật khẩu mới (không tự đăng nhập).
  const passwordWasReset = state?.notice === 'password-reset'

  if (me) return <Navigate to={redirectTo} replace />

  return (
    <main className="flex min-h-full flex-col items-center px-4 py-10 md:justify-center">
      <div className="w-full max-w-sm">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          <h1 className="text-title font-semibold text-ink">Đăng nhập</h1>
          <p className="mb-6 mt-1 text-label text-ink-muted">Dùng email công ty và mật khẩu được cấp.</p>
          {passwordWasReset && (
            <div role="status" className="mb-4 flex gap-2.5 rounded-md bg-success-soft px-3 py-2.5 text-success">
              <CheckCircleIcon className="mt-0.5 size-5 shrink-0" />
              <p className="text-label font-medium">Đã đặt lại mật khẩu. Hãy đăng nhập bằng mật khẩu mới.</p>
            </div>
          )}
          <LoginForm redirectTo={redirectTo} />
        </div>
        <p className="mt-4 text-meta text-ink-muted">
          Chưa có tài khoản? Liên hệ bộ phận Nhân sự hoặc quản trị viên.
        </p>
      </div>
    </main>
  )
}
