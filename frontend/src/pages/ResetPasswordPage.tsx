import { Brand } from '@/components/layout/Brand'
import { ResetPasswordForm } from '@/features/auth'

/** Trang công khai `/reset-password?token=...`: đặt mật khẩu mới từ liên kết trong email. Bố cục giống trang đăng nhập. */
export function ResetPasswordPage() {
  return (
    <main className="flex min-h-full flex-col items-center px-4 py-10 md:justify-center">
      <div className="w-full max-w-md">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          <h1 className="text-title font-semibold text-ink">Đặt mật khẩu mới</h1>
          <p className="mb-6 mt-1 text-label text-ink-muted">
            Sau khi đặt xong, bạn sẽ được chuyển về trang đăng nhập và các phiên đăng nhập cũ sẽ bị đăng xuất.
          </p>
          <ResetPasswordForm />
        </div>
      </div>
    </main>
  )
}
