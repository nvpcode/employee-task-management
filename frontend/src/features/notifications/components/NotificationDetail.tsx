import { formatDateTime } from '@/lib/business-date'

import type { NotificationLog } from '../types'
import { NotificationStatusLabel } from './NotificationStatusLabel'

/** Người được nhắc tới, rút gọn: không hiện khi chính là người nhận (thư nhắc cá nhân), còn lại "A, B và 3 người khác". */
export function mentionedText(log: NotificationLog): string {
  const names = log.employees.map((person) => person.name ?? 'Nhân viên')
  const onlyRecipient = log.employee_count === 1 && log.employees[0]?.id === log.recipient_id
  if (onlyRecipient || names.length === 0) return '—'
  const shown = names.slice(0, 2).join(', ')
  const rest = log.employee_count - Math.min(2, names.length)
  return rest > 0 ? `${shown} và ${rest} người khác` : shown
}

/**
 * Trạng thái kèm số lần thử, lý do (đã lọc, dễ hiểu) và phần chi tiết kỹ thuật thu gọn.
 * Chi tiết kỹ thuật chỉ có với ADMIN; mã thư giúp tra trong hộp thư/nhà cung cấp khi cần.
 */
export function NotificationDetail({ log }: { log: NotificationLog }) {
  const hasExtra = log.technical_detail !== null || log.provider_message_id !== null
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <NotificationStatusLabel status={log.status} />
        {log.attempts > 0 && <span className="text-meta text-ink-muted tabular-nums">Lần thử {log.attempts}</span>}
      </div>
      {log.status === 'retrying' && log.next_retry_at && (
        <p className="text-meta text-ink-muted">
          Sẽ gửi lại lúc <span className="tabular-nums">{formatDateTime(log.next_retry_at)}</span>
        </p>
      )}
      {log.error_message && <p className="max-w-prose text-label text-ink">{log.error_message}</p>}
      {hasExtra && (
        <details className="text-meta text-ink-muted">
          <summary className="inline-flex min-h-11 cursor-pointer items-center md:min-h-0">Chi tiết kỹ thuật</summary>
          <div className="mt-1 flex flex-col gap-1 break-words">
            {log.technical_detail && <p>Lỗi gốc: {log.technical_detail}</p>}
            {log.provider_message_id && <p>Mã thư: {log.provider_message_id}</p>}
          </div>
        </details>
      )}
    </div>
  )
}
