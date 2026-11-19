import { Button } from '@/components/ui/Button'

import type { NotificationLog } from '../types'

interface RetryButtonProps {
  log: NotificationLog
  /** Thông báo này đang được gửi lại. */
  busy: boolean
  /** Có thông báo khác đang gửi lại: khóa nút để chỉ một yêu cầu chạy tại một thời điểm. */
  locked: boolean
  onRetry: (log: NotificationLog) => void
}

/** Nút "Gửi lại", chỉ hiện với thông báo thất bại mà người dùng được phép (backend quyết định qua `can_retry`). */
export function RetryButton({ log, busy, locked, onRetry }: RetryButtonProps) {
  if (!log.can_retry) return null
  return (
    <Button
      variant="secondary"
      loading={busy}
      disabled={locked}
      aria-label={`Gửi lại thông báo cho ${log.recipient_name ?? log.recipient_email}`}
      onClick={() => onRetry(log)}
    >
      Gửi lại
    </Button>
  )
}
