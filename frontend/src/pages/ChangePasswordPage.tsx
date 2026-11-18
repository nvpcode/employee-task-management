import { ChangePasswordForm, useCurrentUser } from '@/features/auth'

/** Trang đổi mật khẩu; hiển thị lời nhắn riêng khi đây là lần đăng nhập đầu (mật khẩu tạm). */
export function ChangePasswordPage() {
  const me = useCurrentUser()

  return (
    <main className="flex min-h-full items-center justify-center px-4 py-10">
      <div className="w-full max-w-sm rounded-lg border border-line bg-surface p-6 sm:p-8">
        <h1 className="text-xl font-semibold text-ink">Đổi mật khẩu</h1>
        <p className="mb-6 mt-1 text-sm text-ink-muted">
          {me.must_change_password
            ? 'Đây là lần đăng nhập đầu tiên. Vui lòng đặt mật khẩu mới để tiếp tục.'
            : 'Nhập mật khẩu hiện tại và mật khẩu mới.'}
        </p>
        <ChangePasswordForm />
      </div>
    </main>
  )
}
