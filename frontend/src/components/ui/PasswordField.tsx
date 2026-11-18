import { useState, type InputHTMLAttributes } from 'react'

import { EyeIcon, EyeOffIcon } from './icons'
import { TextField } from './TextField'

interface PasswordFieldProps extends Omit<InputHTMLAttributes<HTMLInputElement>, 'type'> {
  label: string
  hint?: string
  error?: string
}

/**
 * Ô mật khẩu có nút hiện/ẩn, để người dùng kiểm tra lại thay vì gõ mù (đặc biệt trên điện thoại).
 * Nút nằm trong ô nhập, vùng chạm 44x44px.
 */
export function PasswordField(props: PasswordFieldProps) {
  const [visible, setVisible] = useState(false)

  return (
    <TextField
      {...props}
      type={visible ? 'text' : 'password'}
      trailing={
        <button
          type="button"
          aria-label={visible ? 'Ẩn mật khẩu' : 'Hiện mật khẩu'}
          aria-pressed={visible}
          onClick={() => setVisible((current) => !current)}
          className="flex size-11 items-center justify-center rounded-md text-ink-muted hover:text-ink md:size-10"
        >
          {visible ? <EyeOffIcon /> : <EyeIcon />}
        </button>
      }
    />
  )
}
