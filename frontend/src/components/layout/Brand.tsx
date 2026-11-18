import { Link } from 'react-router-dom'

/**
 * Dấu hiệu thương hiệu tạm thời: nửa mặt trời trên đường chân trời, gợi "đầu ngày làm việc" (mốc xác nhận 09:00).
 * Tên "EDTMS" cũng chỉ là tên tạm (xem PRODUCT.md): khi công ty chốt tên/logo thì thay ở file này.
 */
export function BrandMark({ className = 'size-8' }: { className?: string }) {
  return (
    <svg viewBox="0 0 28 28" aria-hidden="true" className={`shrink-0 text-accent ${className}`}>
      <rect width="28" height="28" rx="7" fill="currentColor" />
      <path d="M7 17.5a7 7 0 0 1 14 0" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
      <path d="M5.5 21h17" fill="none" stroke="#fff" strokeWidth="2" strokeLinecap="round" />
    </svg>
  )
}

/** Dấu hiệu + tên hệ thống. `to` có giá trị thì là liên kết về trang chủ; không có thì chỉ để nhận diện (ví dụ trang đăng nhập). */
export function Brand({ to }: { to?: string }) {
  const content = (
    <>
      <BrandMark />
      <span className="text-heading font-semibold text-ink">EDTMS</span>
    </>
  )
  const classes = 'inline-flex items-center gap-2.5'
  return to ? (
    <Link to={to} className={classes} aria-label="EDTMS, về trang chủ">
      {content}
    </Link>
  ) : (
    <span className={classes}>{content}</span>
  )
}
