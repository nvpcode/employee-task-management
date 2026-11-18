import type { ReactNode } from 'react'

/** Tiêu đề trang, mô tả ngắn và vùng thao tác (nút) bên phải. */
export function PageHeader({
  title,
  description,
  actions,
}: {
  title: string
  description?: string
  actions?: ReactNode
}) {
  return (
    <header className="mb-6 flex flex-wrap items-end justify-between gap-3">
      <div>
        <h1 className="text-title font-semibold text-ink">{title}</h1>
        {description && <p className="mt-1 max-w-prose text-label text-ink-muted">{description}</p>}
      </div>
      {actions}
    </header>
  )
}
