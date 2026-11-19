import type { NotificationSummary, StatusFilterValue } from '../types'

const OPTIONS: ReadonlyArray<{ value: StatusFilterValue; label: string; count: (s: NotificationSummary) => number }> = [
  { value: '', label: 'Tất cả', count: (s) => s.total },
  { value: 'sent', label: 'Thành công', count: (s) => s.sent },
  { value: 'failed', label: 'Thất bại', count: (s) => s.failed },
  { value: 'cancelled', label: 'Đã hủy', count: (s) => s.cancelled },
  { value: 'waiting', label: 'Đang chờ/thử lại', count: (s) => s.waiting },
]

interface SendStatusFilterProps {
  value: StatusFilterValue
  /** Chưa có (đang tải) thì chỉ hiện nhãn, không hiện số. */
  summary: NotificationSummary | undefined
  onChange: (value: StatusFilterValue) => void
}

/** Bộ lọc trạng thái gửi đồng thời là bản tóm tắt: mỗi lựa chọn kèm số thông báo trong khoảng ngày đang xem. */
export function SendStatusFilter({ value, summary, onChange }: SendStatusFilterProps) {
  return (
    <div role="group" aria-label="Lọc theo trạng thái gửi" className="flex flex-wrap gap-2">
      {OPTIONS.map((option) => {
        const selected = value === option.value
        return (
          <button
            key={option.value || 'all'}
            type="button"
            aria-pressed={selected}
            onClick={() => onChange(option.value)}
            className={`inline-flex min-h-11 items-center gap-2 rounded-md border px-3 text-label font-medium transition-colors md:min-h-10 ${
              selected
                ? 'border-accent bg-accent-soft text-accent-strong'
                : 'border-line bg-surface text-ink hover:bg-canvas'
            }`}
          >
            {option.label}
            {summary && <span className="tabular-nums text-ink-muted">{option.count(summary)}</span>}
          </button>
        )
      })}
    </div>
  )
}
