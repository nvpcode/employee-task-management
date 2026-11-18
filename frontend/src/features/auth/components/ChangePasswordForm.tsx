import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'

import { useChangePassword } from '../hooks'

/** Form đổi mật khẩu; kiểm tra khớp "nhập lại" ở client, chính sách độ mạnh do backend quyết định. */
export function ChangePasswordForm() {
  const navigate = useNavigate()
  const changePassword = useChangePassword()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [confirm, setConfirm] = useState('')

  const mismatch = confirm.length > 0 && next !== confirm

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (mismatch) return
    changePassword.mutate(
      { current_password: current, new_password: next },
      { onSuccess: () => navigate('/', { replace: true }) },
    )
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4" noValidate>
      <TextField
        label="Mật khẩu hiện tại"
        type="password"
        autoComplete="current-password"
        value={current}
        onChange={(event) => setCurrent(event.target.value)}
        required
      />
      <TextField
        label="Mật khẩu mới"
        type="password"
        autoComplete="new-password"
        hint="Tối thiểu 10 ký tự, gồm cả chữ và số."
        value={next}
        onChange={(event) => setNext(event.target.value)}
        required
      />
      <TextField
        label="Nhập lại mật khẩu mới"
        type="password"
        autoComplete="new-password"
        error={mismatch ? 'Mật khẩu nhập lại chưa khớp.' : undefined}
        value={confirm}
        onChange={(event) => setConfirm(event.target.value)}
        required
      />
      {changePassword.isError && (
        <p role="alert" className="rounded-md bg-danger-soft px-3 py-2 text-sm text-danger">
          {getErrorMessage(changePassword.error)}
        </p>
      )}
      <Button
        type="submit"
        loading={changePassword.isPending}
        disabled={!current || !next || !confirm || mismatch}
      >
        Đổi mật khẩu
      </Button>
    </form>
  )
}
