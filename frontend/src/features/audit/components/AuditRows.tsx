import { useState } from 'react'

import { formatLogTime, resourceLabel } from '../labels'
import type { AuditLog } from '../types'
import { ChangesDetail } from './ChangesDetail'
import { ExpandButton } from './ExpandButton'

function AuditRow({ log }: { log: AuditLog }) {
  const [open, setOpen] = useState(false)
  const hasChanges = Object.keys(log.changes).length > 0

  return (
    <li className="px-4 py-3.5">
      <p className="font-medium text-ink">{log.action_label}</p>
      <p className="text-meta text-ink-muted">
        {resourceLabel(log.resource)}
        {log.resource_name ? ` · ${log.resource_name}` : ''}
      </p>
      <p className="mt-1 text-meta text-ink-muted">
        {log.actor_name ?? (log.actor_id ? 'Tài khoản không còn' : 'Hệ thống')} ·{' '}
        <span className="tabular-nums">{formatLogTime(log.created_at)}</span>
      </p>
      {hasChanges && (
        <div className="-ml-2 mt-1">
          <ExpandButton expanded={open} onToggle={() => setOpen((v) => !v)} describe={log.action_label} />
        </div>
      )}
      {open && (
        <div className="mt-2 rounded-md bg-canvas/60 p-3">
          <ChangesDetail changes={log.changes} />
        </div>
      )}
    </li>
  )
}

/** Danh sách nhật ký thay đổi cho điện thoại: mỗi bản ghi một hàng xếp chồng, chi tiết mở nội tuyến. */
export function AuditRows({ items }: { items: AuditLog[] }) {
  return (
    <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
      {items.map((log) => (
        <AuditRow key={log.id} log={log} />
      ))}
    </ul>
  )
}
