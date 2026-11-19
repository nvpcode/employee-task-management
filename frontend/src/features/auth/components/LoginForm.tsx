import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { PasswordField } from '@/components/ui/PasswordField'
import { TextField } from '@/components/ui/TextField'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useLogin } from '../hooks'

/** Thông báo lỗi kèm dòng hướng dẫn cách thoát khỏi lỗi, theo mã lỗi nghiệp vụ của backend. */
function describeLoginError(error: unknown): { message: string; hint: string } {
  const message = getErrorMessage(error)
  if (error instanceof ApiError && error.code === 'ACCOUNT_LOCKED') {
    return { message, hint: 'Hãy thử lại sau ít phút, hoặc liên hệ quản trị viên để được mở khóa.' }
  }
  if (error instanceof ApiError && error.code === 'INVALID_CREDENTIALS') {
    return { message, hint: 'Kiểm tra lại email và mật khẩu. Nếu quên mật khẩu, hãy dùng liên kết "Quên mật khẩu?" bên dưới.' }
  }
  return { message, hint: 'Nếu lỗi tiếp diễn, hãy liên hệ quản trị viên.' }
}

/** Form đăng nhập email + mật khẩu; thành công thì chuyển tới `redirectTo`. */
export function LoginForm({ redirectTo }: { redirectTo: string }) {
  const navigate = useNavigate()
  const login = useLogin()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    login.mutate({ email, password }, { onSuccess: () => navigate(redirectTo, { replace: true }) })
  }

  const failure = login.isError ? describeLoginError(login.error) : null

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
      <PasswordField
        label="Mật khẩu"
        autoComplete="current-password"
        value={password}
        onChange={(event) => setPassword(event.target.value)}
        required
      />
      {failure && <InlineAlert hint={failure.hint}>{failure.message}</InlineAlert>}
      <Button type="submit" loading={login.isPending} disabled={!email || !password}>
        Đăng nhập
      </Button>
      <Link to="/forgot-password" className="inline-flex min-h-11 items-center self-start text-label text-accent underline underline-offset-2">
        Quên mật khẩu?
      </Link>
    </form>
  )
}
