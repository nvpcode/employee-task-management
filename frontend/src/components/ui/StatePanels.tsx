import { Button } from './Button'

/** Đang tải dữ liệu. */
export function LoadingState({ label = 'Đang tải…' }: { label?: string }) {
  return (
    <div role="status" className="flex items-center justify-center py-16 text-sm text-ink-muted">
      {label}
    </div>
  )
}

/** Tải lỗi, kèm nút thử lại nếu truyền `onRetry`. */
export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div role="alert" className="flex flex-col items-center gap-3 py-16 text-center">
      <p className="text-sm text-danger">{message}</p>
      {onRetry && (
        <Button variant="secondary" onClick={onRetry}>
          Thử lại
        </Button>
      )}
    </div>
  )
}

/** Không có dữ liệu để hiển thị. */
export function EmptyState({ message }: { message: string }) {
  return <div className="py-16 text-center text-sm text-ink-muted">{message}</div>
}
