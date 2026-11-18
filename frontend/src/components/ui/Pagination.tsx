import { Button } from './Button'

interface PaginationProps {
  page: number
  limit: number
  total: number
  onPageChange: (page: number) => void
}

/** Điều khiển phân trang "Trước / Sau" kèm tổng số bản ghi; ẩn khi chỉ có một trang. */
export function Pagination({ page, limit, total, onPageChange }: PaginationProps) {
  const pageCount = Math.max(1, Math.ceil(total / limit))
  if (pageCount === 1) return null

  return (
    <nav aria-label="Phân trang" className="flex items-center justify-between gap-3 pt-4">
      <p className="text-sm text-ink-muted">
        Trang {page}/{pageCount} · {total} bản ghi
      </p>
      <div className="flex gap-2">
        <Button variant="secondary" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
          Trước
        </Button>
        <Button variant="secondary" disabled={page >= pageCount} onClick={() => onPageChange(page + 1)}>
          Sau
        </Button>
      </div>
    </nav>
  )
}
