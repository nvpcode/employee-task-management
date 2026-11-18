import { useState, type FormEvent } from 'react'
import { useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { PasswordField } from '@/components/ui/PasswordField'
import { getErrorMessage } from '@/lib/api/errors'

import { useChangePassword } from '../hooks'
import { allRulesPassed, evaluatePasswordRules } from '../password-rules'
import { PasswordRules } from './PasswordRules'

/**
 * Form đổi mật khẩu. Quy tắc hiện trực tiếp khi gõ nên người dùng biết còn thiếu gì; nút chỉ bật khi đủ điều kiện.
 * `isFirstLogin`: đang đổi mật khẩu tạm lần đầu (đổi nhãn ô đầu tiên cho đúng ngữ cảnh).
 */
export function ChangePasswordForm({ isFirstLogin }: { isFirstLogin: boolean }) {
  const navigate = useNavigate()
  const changePassword = useChangePassword()
  const [current, setCurrent] = useState('')
  const [next, setNext] = useState('')
  const [confirm, setConfirm] = useState('')

  const rules = evaluatePasswordRules(next, confirm)
  const canSubmit = current.length > 0 && allRulesPassed(rules)

  function handleSubmit(event: FormEvent) {
    event.preventDefault()
    if (!canSubmit) return
    changePassword.mutate(
      { current_password: current, new_password: next },
      { onSuccess: () => navigate('/', { replace: true }) },
    )
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5" noValidate>
      <PasswordField
        label={isFirstLogin ? 'Mật khẩu tạm hiện tại' : 'Mật khẩu hiện tại'}
        autoComplete="current-password"
        value={current}
        onChange={(event) => setCurrent(event.target.value)}
        required
      />
      <PasswordField
        label="Mật khẩu mới"
        autoComplete="new-password"
        value={next}
        onChange={(event) => setNext(event.target.value)}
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

      {changePassword.isError && <InlineAlert>{getErrorMessage(changePassword.error)}</InlineAlert>}

      <Button type="submit" loading={changePassword.isPending} disabled={!canSubmit}>
        Đặt mật khẩu mới
      </Button>
    </form>
  )
}
