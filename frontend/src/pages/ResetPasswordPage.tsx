import { Brand } from '@/components/layout/Brand'
import { ResetPasswordForm } from '@/features/auth'

/** Trang công khai `/reset-password?token=...`: đặt mật khẩu mới từ liên kết trong email. Bố cục giống trang đăng nhập. */
export function ResetPasswordPage() {
  return (
    <main className="flex min-h-full flex-col items-center px-4 py-10 md:justify-center">
      <div className="w-full max-w-md">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          {/* Tiêu đề do form tự vẽ: nó phụ thuộc liên kết còn dùng được hay không, trang không biết điều đó. */}
          <ResetPasswordForm />
        </div>
      </div>
    </main>
  )
}
