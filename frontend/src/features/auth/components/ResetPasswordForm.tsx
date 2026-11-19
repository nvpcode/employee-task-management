import { useEffect, useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { PasswordField } from '@/components/ui/PasswordField'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useResetPassword, useVerifyResetToken } from '../hooks'
import { allRulesPassed, evaluatePasswordRules } from '../password-rules'
import { PasswordRules } from './PasswordRules'

/** Đọc token từ query string (chỉ đọc, không gây hiệu ứng phụ để an toàn với StrictMode). */
function readTokenFromUrl(): string {
  return new URLSearchParams(window.location.search).get('token') ?? ''
}

/** Thông báo + hướng dẫn theo mã lỗi; token sai/hết hạn/đã dùng được báo chung vì backend cố ý không phân biệt. */
function describeResetError(error: unknown): { message: string; hint: string; linkExpired: boolean } {
  if (error instanceof ApiError && error.code === 'INVALID_RESET_TOKEN') {
    return {
      message: 'Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn.',
      hint: 'Mỗi liên kết chỉ dùng được một lần trong 30 phút. Hãy yêu cầu liên kết mới.',
      linkExpired: true,
    }
  }
  if (error instanceof ApiError && error.status === 429) {
    const seconds = error.details.retry_after_seconds
    return {
      message: typeof seconds === 'number' ? `Vui lòng thử lại sau ${seconds} giây.` : error.message,
      hint: 'Bạn đã thử quá nhiều lần. Hãy chờ rồi thử lại.',
      linkExpired: false,
    }
  }
  return {
    message: getErrorMessage(error),
    hint: 'Kiểm tra lại mật khẩu mới rồi thử lại. Nếu lỗi tiếp diễn, hãy yêu cầu liên kết mới.',
    linkExpired: false,
  }
}

const LINK_CLASS = 'inline-flex min-h-11 items-center self-start text-label text-accent underline underline-offset-2'

/** Tiêu đề trang; khi liên kết hỏng thì không hứa hẹn bước "sau khi đặt xong" vì người dùng không đặt được. */
function ResetHeading({ broken }: { broken: boolean }) {
  return (
    <>
      <h1 className="text-title font-semibold text-ink">{broken ? 'Liên kết không dùng được' : 'Đặt mật khẩu mới'}</h1>
      {!broken && (
        <p className="mt-1 text-label text-ink-muted">
          Sau khi đặt xong, bạn sẽ được chuyển về trang đăng nhập và các phiên đăng nhập cũ sẽ bị đăng xuất.
        </p>
      )}
      <div className="mb-6" />
    </>
  )
}

/**
 * Form đặt mật khẩu mới từ liên kết email. Token được giữ trong state rồi XÓA khỏi URL (`replaceState`) để không nằm
 * lại trong lịch sử trình duyệt. Khi mở trang, liên kết được kiểm tra trước (không tiêu thụ token) để báo liên kết hỏng
 * ngay. Thành công thì chuyển về `/login` kèm thông báo; không tự đăng nhập.
 */
export function ResetPasswordForm() {
  const navigate = useNavigate()
  const reset = useResetPassword()
  const [token] = useState(readTokenFromUrl)
  const verify = useVerifyResetToken(token)
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')

  useEffect(() => {
    // Giữ nguyên history.state của React Router, chỉ bỏ query chứa token (idempotent nên chạy hai lần ở StrictMode vẫn ổn).
    if (window.location.search) {
      window.history.replaceState(window.history.state, '', window.location.pathname)
    }
  }, [])

  const rules = evaluatePasswordRules(password, confirm)
  const canSubmit = allRulesPassed(rules)

  // Thiếu token hoặc backend báo token không dùng được: báo ngay, không bắt người dùng gõ mật khẩu rồi mới biết.
  // Lỗi mạng khi kiểm tra KHÔNG rơi vào nhánh này: form vẫn hiện vì bước gửi còn kiểm tra token lần nữa.
  if (!token || verify.data?.valid === false) {
    return (
      <>
        <ResetHeading broken />
        <div className="flex flex-col gap-4">
          <InlineAlert hint="Liên kết trong email chỉ dùng được một lần trong 30 phút. Hãy yêu cầu liên kết mới.">
            Liên kết đặt lại mật khẩu không hợp lệ hoặc đã hết hạn.
          </InlineAlert>
          <div className="flex flex-wrap gap-x-5">
            <Link to="/forgot-password" className={LINK_CLASS}>
              Yêu cầu liên kết mới
            </Link>
            <Link to="/login" className={LINK_CLASS}>
              Quay lại đăng nhập
            </Link>
          </div>
        </div>
      </>
    )
  }

  if (verify.isPending) {
    return (
      <>
        <ResetHeading broken={false} />
        <p role="status" className="py-4 text-label text-ink-muted">
          Đang kiểm tra liên kết…
        </p>
      </>
    )
  }

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!canSubmit) return
    reset.mutate(
      { token, new_password: password },
      {
        onSuccess: () =>
          navigate('/login', { replace: true, state: { notice: 'password-reset' } }),
      },
    )
  }

  const failure = reset.isError ? describeResetError(reset.error) : null

  return (
    <>
    <ResetHeading broken={false} />
    <form onSubmit={handleSubmit} className="flex flex-col gap-5" noValidate>
      <PasswordField
        label="Mật khẩu mới"
        autoComplete="new-password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        required
      />
      <PasswordField
        label="Nhập lại mật khẩu mới"
        autoComplete="new-password"
        value={confirm}
        onChange={(event) => setConfirm(event.target.value)}
        required
      />

      <PasswordRules rules={rules} />

      {failure && <InlineAlert hint={failure.hint}>{failure.message}</InlineAlert>}

      <Button type="submit" loading={reset.isPending} disabled={!canSubmit}>
        Đặt mật khẩu mới
      </Button>
      {failure?.linkExpired && (
        <Link to="/forgot-password" className={LINK_CLASS}>
          Yêu cầu liên kết mới
        </Link>
      )}
    </form>
    </>
  )
}
