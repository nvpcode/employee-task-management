import { useId, type InputHTMLAttributes } from 'react'

interface TextFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  label: string
  /** Gợi ý hiện dưới ô nhập khi không có lỗi. */
  hint?: string
  /** Thông báo lỗi; có giá trị thì ô nhập được đánh dấu không hợp lệ. */
  error?: string
}

/** Ô nhập có nhãn, gợi ý và lỗi; gắn đúng liên kết nhãn/mô tả để trình đọc màn hình hiểu. */
export function TextField({ label, hint, error, className = '', ...rest }: TextFieldProps) {
  const id = useId()
  const describedBy = error || hint ? `${id}-desc` : undefined

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-ink">
        {label}
      </label>
      <input
        id={id}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy}
        className={`h-10 rounded-md border bg-surface px-3 text-sm text-ink placeholder:text-ink-muted/70 ${
          error ? 'border-danger' : 'border-line'
        } ${className}`}
        {...rest}
      />
      {(error || hint) && (
        <p id={describedBy} className={`text-sm ${error ? 'text-danger' : 'text-ink-muted'}`}>
          {error ?? hint}
        </p>
      )}
    </div>
  )
}
