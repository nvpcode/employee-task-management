import { formatDateTime, formatDayMonth } from '@/lib/business-date'

import type { NotificationLog, RetryFeedback } from '../types'
import { NotificationDetail, mentionedText } from './NotificationDetail'
import { RetryButton } from './RetryButton'

interface NotificationRowsProps {
  items: NotificationLog[]
  retryingId: string | null
  feedback: Readonly<Record<string, RetryFeedback>>
  onRetry: (log: NotificationLog) => void
  onDismissFeedback: (log: NotificationLog) => void
}

/** Danh sách nhật ký cho điện thoại: mỗi thông báo một hàng xếp chồng, không cắt cột. */
export function NotificationRows({ items, retryingId, feedback, onRetry, onDismissFeedback }: NotificationRowsProps) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((log) => {
        const mentioned = mentionedText(log)
        return (
          <li key={log.id} className="flex flex-col gap-2.5 px-4 py-3.5">
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="font-medium text-ink">{log.recipient_name ?? 'Nhân viên'}</p>
                <p className="break-all text-meta text-ink-muted">{log.recipient_email}</p>
              </div>
              <p className="shrink-0 text-meta text-ink-muted tabular-nums">{formatDayMonth(log.business_date)}</p>
            </div>
            <p className="text-label text-ink-muted">
              {log.rule_label}
              {mentioned !== '—' && <> · Nhắc tới: {mentioned}</>}
            </p>
            <NotificationDetail log={log} />
            {log.sent_at && (
              <p className="text-meta text-ink-muted">
                Gửi lúc <span className="tabular-nums">{formatDateTime(log.sent_at)}</span>
              </p>
            )}
            <RetryButton
              log={log}
              busy={retryingId === log.id}
              locked={retryingId !== null}
              feedback={feedback[log.id]}
              onRetry={onRetry}
              onDismissFeedback={onDismissFeedback}
            />
          </li>
        )
      })}
    </ul>
  )
}
