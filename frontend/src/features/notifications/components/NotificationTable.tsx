import { formatDateTime, formatDayMonth } from '@/lib/business-date'

import type { NotificationLog, RetryFeedback } from '../types'
import { NotificationDetail, mentionedText } from './NotificationDetail'
import { RetryButton } from './RetryButton'

interface NotificationTableProps {
  /** Dòng hiển thị (đã phủ trạng thái "đang chờ gửi" nếu vừa bấm Gửi lại thành công). */
  items: NotificationLog[]
  retryingId: string | null
  feedback: Readonly<Record<string, RetryFeedback>>
  onRetry: (log: NotificationLog) => void
  onDismissFeedback: (log: NotificationLog) => void
}

/** Bảng nhật ký gửi cho màn hình rộng (từ `md`); trên điện thoại dùng `NotificationRows`. */
export function NotificationTable({ items, retryingId, feedback, onRetry, onDismissFeedback }: NotificationTableProps) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Ngày</th>
            <th scope="col" className="px-4 py-3">Loại</th>
            <th scope="col" className="px-4 py-3">Người nhận</th>
            <th scope="col" className="px-4 py-3">Nhắc tới</th>
            <th scope="col" className="px-4 py-3">Trạng thái</th>
            <th scope="col" className="px-4 py-3">Gửi lúc</th>
            <th scope="col" className="px-4 py-3"><span className="sr-only">Thao tác</span></th>
          </tr>
        </thead>
        <tbody>
          {items.map((log) => (
            <tr key={log.id} className="border-b border-line align-top last:border-b-0 hover:bg-canvas/50">
              <td className="px-4 py-3 tabular-nums text-ink-muted">{formatDayMonth(log.business_date)}</td>
              <td className="px-4 py-3 text-ink">{log.rule_label}</td>
              <td className="px-4 py-3">
                <p className="font-medium text-ink">{log.recipient_name ?? 'Nhân viên'}</p>
                <p className="break-all text-meta text-ink-muted">{log.recipient_email}</p>
              </td>
              <td className="px-4 py-3 text-ink-muted">{mentionedText(log)}</td>
              <td className="px-4 py-3">
                <NotificationDetail log={log} />
              </td>
              <td className="px-4 py-3 tabular-nums text-ink-muted">{log.sent_at ? formatDateTime(log.sent_at) : '—'}</td>
              <td className="px-4 py-3 text-right">
                <RetryButton
                  log={log}
                  busy={retryingId === log.id}
                  locked={retryingId !== null}
                  feedback={feedback[log.id]}
                  onRetry={onRetry}
                  onDismissFeedback={onDismissFeedback}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
