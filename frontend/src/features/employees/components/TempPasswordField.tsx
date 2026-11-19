import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { EyeIcon, EyeOffIcon } from '@/components/ui/icons'
import { TextField } from '@/components/ui/TextField'

import { findPasswordProblem, generateTempPassword } from '../temp-password'

interface TempPasswordFieldProps {
  value: string
  onChange: (value: string) => void
  /** Lỗi từ backend (ví dụ mật khẩu quá phổ biến); ưu tiên hơn gợi ý phía client. */
  serverError?: string
}

/**
 * Ô mật khẩu tạm của nhân viên mới. Khác ô mật khẩu thường ở chỗ HR cần ĐỌC được mật khẩu để chuyển cho nhân viên,
 * nên có nút sinh ngẫu nhiên (tự hiện ra để chép) và nút sao chép. Mật khẩu chỉ nằm trong bộ nhớ form, không lưu đâu cả.
 */
export function TempPasswordField({ value, onChange, serverError }: TempPasswordFieldProps) {
  const [visible, setVisible] = useState(false)
  const [copyState, setCopyState] = useState<'idle' | 'done' | 'failed'>('idle')

  const clientProblem = value === '' ? null : findPasswordProblem(value)

  function generate() {
    onChange(generateTempPassword())
    setVisible(true) // sinh xong phải thấy được ngay, nếu không HR không có gì để chuyển cho nhân viên
    setCopyState('idle')
  }

  async function copy() {
    try {
      await navigator.clipboard.writeText(value)
      setCopyState('done')
    } catch {
      setCopyState('failed') // trình duyệt chặn clipboard: HR tự chọn và chép từ ô đang hiện
      setVisible(true)
    }
  }

  return (
    <div className="flex flex-col gap-3">
      <TextField
        label="Mật khẩu tạm"
        required
        autoComplete="new-password"
        spellCheck={false}
        type={visible ? 'text' : 'password'}
        value={value}
        onChange={(event) => {
          onChange(event.target.value)
          setCopyState('idle')
        }}
        error={serverError ?? clientProblem ?? undefined}
        hint="Ít nhất 10 ký tự, có cả chữ và số. Nhân viên bắt buộc phải đổi mật khẩu này ở lần đăng nhập đầu tiên."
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
      <div className="flex flex-wrap items-center gap-2">
        <Button variant="secondary" onClick={generate}>
          Sinh mật khẩu ngẫu nhiên
        </Button>
        <Button variant="secondary" onClick={() => void copy()} disabled={value === ''}>
          Sao chép
        </Button>
        <span role="status" className="text-meta text-ink-muted">
          {copyState === 'done' && 'Đã sao chép mật khẩu.'}
          {copyState === 'failed' && 'Không sao chép được, hãy chọn và chép thủ công.'}
        </span>
      </div>
      <p className="max-w-prose text-meta text-ink-muted">
        Hãy chuyển mật khẩu này cho nhân viên qua kênh an toàn (gặp trực tiếp hoặc tin nhắn riêng), không gửi vào email
        chung hay nhóm chat. Sau khi tạo, hệ thống không hiển thị lại mật khẩu.
      </p>
    </div>
  )
}
