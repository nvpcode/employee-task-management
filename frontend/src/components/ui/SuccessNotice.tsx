import type { ReactNode } from 'react'

import { CheckCircleIcon } from './icons'

interface SuccessNoticeProps {
  children: ReactNode
  /** Có thì hiện nút đóng; không có thì thông báo tự mất theo luồng của nơi dùng (ví dụ khi mở form khác). */
  onDismiss?: () => void
  className?: string
}

/**
 * Thông báo thành công dùng chung, cặp đôi với `InlineAlert` (lỗi): nền Thành Công nhạt, biểu tượng + chữ (không chỉ
 * dựa vào màu xanh) và `role="status"` để trình đọc màn hình đọc lên mà không cắt ngang người dùng như `alert`.
 * Mọi màn dùng chung một kiểu để "đã lưu" trông giống nhau ở mọi nơi.
 */
export function SuccessNotice({ children, onDismiss, className = '' }: SuccessNoticeProps) {
  return (
    <div role="status" className={`flex items-start gap-2.5 rounded-md bg-success-soft px-3 py-2.5 text-success ${className}`}>
      <CheckCircleIcon className="mt-0.5 size-5" />
      <p className="min-w-0 flex-1 text-label font-medium">{children}</p>
      {onDismiss && (
        // Vùng chạm 44px trên điện thoại (40px từ `md`) dù biểu tượng chỉ 16px; lề âm giữ khung thông báo không cao thêm.
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Đóng thông báo"
          className="-my-2.5 -mr-3 inline-flex size-11 shrink-0 items-center justify-center rounded-md text-success transition-colors hover:bg-success/10 md:size-10"
        >
          <svg
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth={1.75}
            strokeLinecap="round"
            aria-hidden="true"
            className="size-4"
          >
            <path d="M6 6l12 12M18 6L6 18" />
          </svg>
        </button>
      )}
    </div>
  )
}
