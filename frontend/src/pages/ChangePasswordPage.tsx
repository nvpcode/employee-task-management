import { Brand } from '@/components/layout/Brand'
import { Button } from '@/components/ui/Button'
import { ChangePasswordForm, useCurrentUser, useSignOut } from '@/features/auth'

/**
 * Trang đổi mật khẩu. Lần đăng nhập đầu (mật khẩu tạm) giải thích vì sao phải đổi và có lối thoát "Đăng xuất"
 * cho người lỡ vào nhầm tài khoản.
 */
export function ChangePasswordPage() {
  const me = useCurrentUser()
  const { signOut, isPending } = useSignOut()
  const isFirstLogin = me.must_change_password

  return (
    <main className="flex min-h-full flex-col items-center px-4 py-8 md:justify-center">
      <div className="w-full max-w-md">
        <Brand />
        <div className="mt-6 rounded-lg border border-line bg-surface p-6 sm:p-8">
          <h1 className="text-title font-semibold text-ink">
            {isFirstLogin ? 'Đặt mật khẩu riêng của bạn' : 'Đổi mật khẩu'}
          </h1>
          <p className="mb-6 mt-2 text-label text-ink-muted">
            {isFirstLogin
              ? 'Mật khẩu hiện tại là mật khẩu tạm do người cấp tài khoản đặt, nên họ biết nó. Đặt mật khẩu mới để chỉ mình bạn đăng nhập được. Chỉ cần làm một lần.'
              : 'Nhập mật khẩu hiện tại và mật khẩu mới. Các phiên đăng nhập khác sẽ bị đăng xuất.'}
          </p>
          <ChangePasswordForm isFirstLogin={isFirstLogin} />
        </div>
        <div className="mt-4 text-meta text-ink-muted">
          <p>Đang đăng nhập là {me.email}.</p>
          {/* -ml-4 bù đúng phần đệm trái mặc định (px-4) của Button để chữ thẳng hàng với dòng phía trên */}
          <Button variant="ghost" onClick={signOut} loading={isPending} className="-ml-4">
            Không phải bạn? Đăng xuất
          </Button>
        </div>
      </div>
    </main>
  )
}
