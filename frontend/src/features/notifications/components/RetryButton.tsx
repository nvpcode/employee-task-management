import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SuccessNotice } from '@/components/ui/SuccessNotice'

import type { NotificationLog, RetryFeedback } from '../types'

interface RetryButtonProps {
  log: NotificationLog
  /** Thông báo này đang được gửi lại. */
  busy: boolean
  /** Có thông báo khác đang gửi lại: khóa nút để chỉ một yêu cầu chạy tại một thời điểm. */
  locked: boolean
  /** Kết quả lần "Gửi lại" gần nhất của chính dòng này (nếu có). */
  feedback: RetryFeedback | undefined
  onRetry: (log: NotificationLog) => void
  onDismissFeedback: (log: NotificationLog) => void
}

/**
 * Nút "Gửi lại" kèm phản hồi ngay tại dòng. Nút chỉ hiện với thông báo thất bại mà người dùng được phép (backend quyết
 * định qua `can_retry`). Vùng `aria-live` luôn có mặt khi dòng có nút/phản hồi để trình đọc màn hình đọc đúng chỗ
 * dòng đó, thay vì một thông báo ở đầu danh sách mà người đang ở dòng thứ 15 không thấy.
 */
export function RetryButton({ log, busy, locked, feedback, onRetry, onDismissFeedback }: RetryButtonProps) {
  // Sau khi gửi lại, làm mới dữ liệu đưa `can_retry` về false; vẫn giữ vùng này nếu còn phản hồi cần hiện.
  if (!log.can_retry && !feedback) return null
  return (
    <div aria-live="polite" className="flex flex-col items-start gap-2 md:items-end md:text-left">
      {log.can_retry && feedback?.kind !== 'queued' && (
        <Button
          variant="secondary"
          loading={busy}
          disabled={locked}
          aria-label={`Gửi lại thông báo cho ${log.recipient_name ?? log.recipient_email}`}
          onClick={() => onRetry(log)}
        >
          {feedback?.kind === 'error' ? 'Thử lại' : 'Gửi lại'}
        </Button>
      )}
      {feedback?.kind === 'queued' && (
        <SuccessNotice onDismiss={() => onDismissFeedback(log)} className="w-full md:max-w-xs">
          Đã xếp lịch gửi lại cho {feedback.recipient}. Hệ thống sẽ gửi trong vài phút.
        </SuccessNotice>
      )}
      {feedback?.kind === 'error' && (
        <div className="flex w-full flex-col items-start gap-1 md:max-w-xs">
          <InlineAlert hint="Thông báo chưa được xếp lịch gửi lại. Thử lại sau ít phút, hoặc đóng và kiểm tra email trong hồ sơ người nhận.">
            {feedback.message}
          </InlineAlert>
          <Button variant="ghost" onClick={() => onDismissFeedback(log)}>
            Đóng
          </Button>
        </div>
      )}
    </div>
  )
}
