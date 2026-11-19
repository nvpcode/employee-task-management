import type { ReactNode } from 'react'

/**
 * Tiêu đề trang, mô tả ngắn và vùng thao tác (nút) bên phải. Nút tạo chính của mỗi màn đặt ở `actions` để luôn nằm cùng
 * một chỗ: căn phải trên màn rộng; trên điện thoại không đủ chỗ thì xuống dòng dưới tiêu đề, căn trái theo chữ.
 */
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
        {description && <p className="mt-1 max-w-3xl text-label text-ink-muted">{description}</p>}
      </div>
      {actions && <div className="flex flex-wrap gap-2">{actions}</div>}
    </header>
  )
}
