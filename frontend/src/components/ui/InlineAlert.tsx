import type { ReactNode } from 'react'

import { AlertCircleIcon } from './icons'

/**
 * Thông báo lỗi ngay trong form. Có biểu tượng + chữ (không chỉ dựa vào màu hồng) và `role="alert"` để trình đọc
 * màn hình đọc ngay khi xuất hiện. `hint` là dòng hướng dẫn cách thoát khỏi lỗi.
 */
export function InlineAlert({ children, hint }: { children: ReactNode; hint?: string }) {
  return (
    <div role="alert" className="flex gap-2.5 rounded-md bg-danger-soft px-3 py-2.5 text-danger">
      <AlertCircleIcon className="mt-0.5 size-5" />
      <div className="text-label">
        <p className="font-medium">{children}</p>
        {hint && <p className="mt-0.5 text-meta">{hint}</p>}
      </div>
    </div>
  )
}
