import type { CheckinStatus, StatusSummary } from '../types'

type Value = CheckinStatus | ''

/** Thứ tự theo mức cần xử lý (chưa xác nhận, trễ, đúng giờ, miễn trừ), khớp `AttentionFilter` ở Tổng quan. */
const OPTIONS: ReadonlyArray<{ value: Value; label: string; count: (s: StatusSummary) => number }> = [
  { value: '', label: 'Tất cả', count: (s) => s.total },
  { value: 'not_checked_in', label: 'Chưa xác nhận', count: (s) => s.not_checked_in },
  { value: 'late', label: 'Trễ', count: (s) => s.late },
  { value: 'on_time', label: 'Đúng giờ', count: (s) => s.on_time },
  { value: 'exempt', label: 'Miễn trừ', count: (s) => s.exempt },
]

interface StatusFilterProps {
  value: Value
  summary: StatusSummary
  onChange: (value: Value) => void
}

/**
 * Bộ lọc theo trạng thái, đồng thời là bản tổng hợp: mỗi lựa chọn kèm số người. Thay cho dãy thẻ số lớn, vì quản lý
 * cần "ai chưa xác nhận" để hành động chứ không cần con số trang trí. Số đếm tính trên cả nhóm, không đổi khi lọc.
 */
export function StatusFilter({ value, summary, onChange }: StatusFilterProps) {
  return (
    <div role="group" aria-label="Lọc theo trạng thái" className="flex flex-wrap gap-2">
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
            <span className="tabular-nums text-ink-muted">{option.count(summary)}</span>
          </button>
        )
      })}
    </div>
  )
}
