import { formatLogTime } from '../labels'
import type { LoginLog } from '../types'
import { LoginResultLabel } from './LoginResultLabel'

/** Bảng nhật ký đăng nhập cho màn hình rộng (từ `md`); trên điện thoại dùng `LoginLogRows`. */
export function LoginLogTable({ items }: { items: LoginLog[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Thời điểm</th>
            <th scope="col" className="px-4 py-3">Email</th>
            <th scope="col" className="px-4 py-3">Kết quả</th>
            <th scope="col" className="px-4 py-3">Địa chỉ IP</th>
            <th scope="col" className="px-4 py-3">Thiết bị</th>
          </tr>
        </thead>
        <tbody>
          {items.map((log) => (
            <tr key={log.id} className="border-b border-line align-top last:border-b-0 hover:bg-canvas/50">
              <td className="whitespace-nowrap px-4 py-3 tabular-nums text-ink-muted">{formatLogTime(log.logged_in_at)}</td>
              <td className="px-4 py-3 text-ink">
                <span className="break-all font-medium">{log.email}</span>
                {log.user_name && <span className="block text-meta text-ink-muted">{log.user_name}</span>}
              </td>
              <td className="px-4 py-3">
                <LoginResultLabel log={log} />
              </td>
              <td className="px-4 py-3 tabular-nums text-ink-muted">{log.ip ?? '—'}</td>
              <td className="max-w-64 px-4 py-3 text-meta text-ink-muted">
                <span className="line-clamp-2 break-words" title={log.user_agent ?? undefined}>
                  {log.user_agent ?? '—'}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
