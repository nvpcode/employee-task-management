import type { ButtonHTMLAttributes } from 'react'

type Variant = 'primary' | 'secondary' | 'ghost' | 'caution'

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant
  /** Đang xử lý: khóa nút và đổi nhãn để tránh bấm lặp. */
  loading?: boolean
}

// Nút vô hiệu hóa của "primary" dùng màu trung tính (không phải accent nhạt đi) để trông rõ là "chưa sẵn sàng", không phải "hỏng".
const VARIANT_CLASSES: Record<Variant, string> = {
  primary:
    'bg-accent text-white hover:bg-accent-strong disabled:bg-line-soft disabled:text-ink-muted disabled:hover:bg-line-soft',
  secondary:
    'border border-line bg-surface text-ink hover:bg-canvas disabled:bg-line-soft disabled:text-ink-muted',
  ghost: 'text-ink-muted hover:bg-line-soft hover:text-ink disabled:opacity-60',
  // "caution" dành cho nút chốt thao tác khó hoàn tác/ảnh hưởng nhiều người: nền Cảnh Báo đặc (không phải màu nhấn của nút
  // chính) để người dùng nhận ra đây không phải thao tác lưu thường. Chữ trắng trên warning 7.48:1; hover warning-strong
  // 10.59:1; vô hiệu hóa dùng cùng cặp xám trung tính như "primary" (5.62:1). Không dùng màu Nguy Hiểm vì đó dành cho lỗi thật.
  caution:
    'bg-warning text-white hover:bg-warning-strong disabled:bg-line-soft disabled:text-ink-muted disabled:hover:bg-line-soft',
}

/**
 * Nút bấm dùng chung. Mặc định `type="button"` để không vô tình submit form.
 * Cao 44px trên điện thoại (vùng chạm tối thiểu), 40px từ màn hình `md` trở lên.
 */
export function Button({
  variant = 'primary',
  loading = false,
  disabled,
  className = '',
  type = 'button',
  children,
  ...rest
}: ButtonProps) {
  return (
    <button
      type={type}
      disabled={disabled || loading}
      aria-busy={loading || undefined}
      className={`inline-flex h-11 items-center justify-center rounded-md px-4 text-label font-medium transition-colors disabled:cursor-not-allowed md:h-10 ${VARIANT_CLASSES[variant]} ${className}`}
      {...rest}
    >
      {loading ? 'Đang xử lý…' : children}
    </button>
  )
}
