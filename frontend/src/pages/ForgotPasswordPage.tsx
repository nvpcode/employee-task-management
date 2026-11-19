import { Brand } from '@/components/layout/Brand'
import { ForgotPasswordForm } from '@/features/auth'

/** Trang công khai `/forgot-password`: nhập email để nhận liên kết đặt lại mật khẩu. Bố cục giống trang đăng nhập. */
export function ForgotPasswordPage() {
  return (
    <main className="flex min-h-full flex-col items-center px-4 py-10 md:justify-center">
      <div className="w-full max-w-sm">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          <h1 className="text-title font-semibold text-ink">Quên mật khẩu</h1>
          <p className="mb-6 mt-1 text-label text-ink-muted">
            Nhập email công ty. Nếu có tài khoản, chúng tôi sẽ gửi liên kết để bạn đặt mật khẩu mới.
          </p>
          <ForgotPasswordForm />
        </div>
      </div>
    </main>
  )
}
