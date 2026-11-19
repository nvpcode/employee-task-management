import { formatLogTime } from '../labels'
import type { LoginLog } from '../types'
import { LoginResultLabel } from './LoginResultLabel'

/** Danh sách nhật ký đăng nhập cho điện thoại: mỗi lần thử một hàng xếp chồng đủ email, kết quả, IP và thiết bị. */
export function LoginLogRows({ items }: { items: LoginLog[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((log) => (
        <li key={log.id} className="px-4 py-3.5">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="break-all font-medium text-ink">{log.email}</p>
              {log.user_name && <p className="text-meta text-ink-muted">{log.user_name}</p>}
            </div>
            <LoginResultLabel log={log} />
          </div>
          <p className="mt-1 text-meta text-ink-muted tabular-nums">
            {formatLogTime(log.logged_in_at)}
            {log.ip ? ` · ${log.ip}` : ''}
          </p>
          {log.user_agent && <p className="mt-0.5 line-clamp-2 break-words text-meta text-ink-muted">{log.user_agent}</p>}
        </li>
      ))}
    </ul>
  )
}
