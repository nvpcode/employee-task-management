import { useId, type InputHTMLAttributes, type ReactNode } from 'react'

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string
  /** Gợi ý hiện dưới ô nhập khi không có lỗi. */
  hint?: string
  /** Thông báo lỗi; có giá trị thì ô nhập được đánh dấu không hợp lệ. */
  error?: string
  /** Phần tử đặt bên phải trong ô nhập (ví dụ nút hiện/ẩn mật khẩu). */
  trailing?: ReactNode
}

/** Ô nhập có nhãn, gợi ý và lỗi; gắn đúng liên kết nhãn/mô tả để trình đọc màn hình hiểu. Cỡ chữ 16px để iOS không tự phóng to. */
export function TextField({ label, hint, error, trailing, className = '', ...rest }: TextFieldProps) {
  const id = useId()
  const describedBy = error || hint ? `${id}-desc` : undefined

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-label font-medium text-ink">
        {label}
      </label>
      <div className="relative">
        <input
          id={id}
          aria-invalid={error ? true : undefined}
          aria-describedby={describedBy}
          className={`h-11 w-full rounded-md border bg-surface px-3 text-body text-ink md:h-10 ${
            error ? 'border-danger' : 'border-line'
          } ${trailing ? 'pr-12' : ''} ${className}`}
          {...rest}
        />
        {trailing && <div className="absolute inset-y-0 right-0 flex items-center">{trailing}</div>}
      </div>
      {(error || hint) && (
        <p id={describedBy} className={`text-meta ${error ? 'font-medium text-danger' : 'text-ink-muted'}`}>
          {error ?? hint}
        </p>
      )}
    </div>
  )
}
