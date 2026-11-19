import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { TextField } from '@/components/ui/TextField'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useForgotPassword } from '../hooks'

/** Số giây phải chờ từ lỗi 429 (ưu tiên `details.retry_after_seconds` của backend), hoặc null nếu không phải lỗi giới hạn. */
function getRetryAfterSeconds(error: unknown): number | null {
  if (!(error instanceof ApiError) || error.status !== 429) return null
  const seconds = error.details.retry_after_seconds
  return typeof seconds === 'number' ? seconds : null
}

/**
 * Form yêu cầu liên kết đặt lại mật khẩu. Sau khi gửi LUÔN hiện cùng một thông điệp (kể cả email không có trong hệ
 * thống) để không lộ tài khoản; chỉ lỗi mạng và lỗi giới hạn tần suất được báo riêng.
 */
export function ForgotPasswordForm() {
  const forgot = useForgotPassword()
  const [email, setEmail] = useState('')

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!email.trim()) return
    forgot.mutate({ email: email.trim() })
  }

  if (forgot.isSuccess) {
    return (
      <div className="flex flex-col gap-4">
        {/* Câu chữ cố ý trung lập (không xác nhận email có tồn tại), nhưng yêu cầu gửi đi đã thành công thật, nên vẫn
            dùng kiểu thông báo thành công chung như trước đây. */}
        <SuccessNotice>Nếu email tồn tại trong hệ thống, chúng tôi đã gửi hướng dẫn đặt lại mật khẩu.</SuccessNotice>
        <p className="text-label text-ink-muted">
          Liên kết có hiệu lực 30 phút. Nếu chưa thấy email, hãy kiểm tra thư mục thư rác, hoặc thử lại sau vài phút.
        </p>
        <Link to="/login" className="inline-flex min-h-11 items-center self-start text-label text-accent underline underline-offset-2">
          Quay lại đăng nhập
        </Link>
      </div>
    )
  }

  const retryAfter = forgot.isError ? getRetryAfterSeconds(forgot.error) : null

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
      <TextField
        label="Email công ty"
        type="email"
        inputMode="email"
        autoComplete="username"
        autoCapitalize="none"
        spellCheck={false}
        value={email}
        onChange={(event) => setEmail(event.target.value)}
        required
      />
      {forgot.isError && (
        <InlineAlert
          hint={
            retryAfter !== null
              ? 'Bạn đã yêu cầu quá nhiều lần. Hãy chờ rồi thử lại.'
              : 'Kiểm tra kết nối mạng rồi thử lại. Nếu lỗi tiếp diễn, hãy liên hệ quản trị viên.'
          }
        >
          {retryAfter !== null ? `Vui lòng thử lại sau ${retryAfter} giây.` : getErrorMessage(forgot.error)}
        </InlineAlert>
      )}
      <Button type="submit" loading={forgot.isPending} disabled={!email.trim()}>
        Gửi liên kết đặt lại
      </Button>
      {/* Nút mờ khi ô trống là trạng thái vô hiệu hóa chuẩn (như LoginForm); dòng này nói rõ vì sao, để không trông như lỗi. */}
      {!email.trim() && <p className="-mt-2 text-meta text-ink-muted">Nhập email để gửi liên kết.</p>}
      <Link to="/login" className="inline-flex min-h-11 items-center self-start text-label text-accent underline underline-offset-2">
        Quay lại đăng nhập
      </Link>
    </form>
  )
}
