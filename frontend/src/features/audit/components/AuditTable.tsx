import { useState } from 'react'

import { formatLogTime, resourceLabel } from '../labels'
import type { AuditLog } from '../types'
import { ChangesDetail } from './ChangesDetail'
import { ExpandButton } from './ExpandButton'

const COLUMN_COUNT = 5

function AuditTableRow({ log }: { log: AuditLog }) {
  const [open, setOpen] = useState(false)
  const hasChanges = Object.keys(log.changes).length > 0

  return (
    <>
      <tr className="border-b border-line align-top hover:bg-canvas/50">
        <td className="whitespace-nowrap px-4 py-3 tabular-nums text-ink-muted">{formatLogTime(log.created_at)}</td>
        <td className="px-4 py-3 text-ink">{log.actor_name ?? (log.actor_id ? 'Tài khoản không còn' : 'Hệ thống')}</td>
        <td className="px-4 py-3 font-medium text-ink">{log.action_label}</td>
        <td className="px-4 py-3 text-ink">
          <span className="text-ink-muted">{resourceLabel(log.resource)}</span>
          {log.resource_name && <span className="block font-medium">{log.resource_name}</span>}
        </td>
        <td className="px-4 py-3 text-right">
          {hasChanges && (
            <ExpandButton expanded={open} onToggle={() => setOpen((v) => !v)} describe={log.action_label} />
          )}
        </td>
      </tr>
      {open && (
        <tr className="border-b border-line bg-canvas/60">
          <td colSpan={COLUMN_COUNT} className="px-4 py-3">
            <ChangesDetail changes={log.changes} />
          </td>
        </tr>
      )}
    </>
  )
}

/** Bảng nhật ký thay đổi cho màn hình rộng (từ `md`); trên điện thoại dùng `AuditRows`. */
export function AuditTable({ items }: { items: AuditLog[] }) {
  return (
    <div className="overflow-hidden rounded-lg border border-line bg-surface">
      <table className="w-full text-left text-label">
        <thead className="border-b border-line bg-canvas/60 text-meta font-semibold text-ink-muted">
          <tr>
            <th scope="col" className="px-4 py-3">Thời điểm</th>
            <th scope="col" className="px-4 py-3">Người thực hiện</th>
            <th scope="col" className="px-4 py-3">Hành động</th>
            <th scope="col" className="px-4 py-3">Đối tượng</th>
            <th scope="col" className="px-4 py-3"><span className="sr-only">Chi tiết</span></th>
          </tr>
        </thead>
        <tbody>
          {items.map((log) => (
            <AuditTableRow key={log.id} log={log} />
          ))}
        </tbody>
      </table>
    </div>
  )
}
