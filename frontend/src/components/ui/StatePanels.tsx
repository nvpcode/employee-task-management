import type { ReactNode } from 'react'

import { Button } from './Button'

/** Đang tải dữ liệu. */
export function LoadingState({ label = 'Đang tải…' }: { label?: string }) {
  return (
    <div role="status" className="flex items-center justify-center py-16 text-label text-ink-muted">
      {label}
    </div>
  )
}

/** Tải lỗi, kèm nút thử lại nếu truyền `onRetry`. */
export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-col items-center gap-3 py-16 text-center">
      <p className="text-label font-medium text-danger">{message}</p>
      {onRetry && (
        <Button variant="secondary" onClick={onRetry}>
          Thử lại
        </Button>
      )}
    </div>
  )
}

/** Không có dữ liệu để hiển thị; `action` là hướng đi tiếp (ví dụ nút "Xóa bộ lọc"). */
export function EmptyState({ message, action }: { message: string; action?: ReactNode }) {
  return (
    <div className="flex flex-col items-center gap-3 rounded-lg border border-dashed border-line px-4 py-14 text-center">
      <p className="max-w-prose text-label text-ink-muted">{message}</p>
      {action}
    </div>
  )
}
