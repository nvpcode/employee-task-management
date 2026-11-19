import type { CheckinStatus, StatusSummary } from '../types'

type Value = CheckinStatus | ''

/** Rỗng là danh sách mặc định của backend (chưa xác nhận + trễ), nên số đếm của nó là tổng hai trạng thái đó. */
const OPTIONS: ReadonlyArray<{ value: Value; label: string; count: (s: StatusSummary) => number }> = [
  { value: '', label: 'Chưa xác nhận và trễ', count: (s) => s.not_checked_in + s.late },
  { value: 'not_checked_in', label: 'Chưa xác nhận', count: (s) => s.not_checked_in },
  { value: 'late', label: 'Trễ', count: (s) => s.late },
  { value: 'on_time', label: 'Đúng giờ', count: (s) => s.on_time },
  { value: 'exempt', label: 'Miễn trừ', count: (s) => s.exempt },
]

interface AttentionFilterProps {
  value: Value
  summary: StatusSummary
  onChange: (value: Value) => void
}

/**
 * Lọc danh sách "Cần chú ý" theo trạng thái, cùng kiểu với bộ lọc của "Nhóm hôm nay" (`StatusFilter` ở checkins):
 * nút bật/tắt kèm số, thay cho ô chọn ẩn các lựa chọn. Số lấy từ `summary` của API (lượt-ngày trong cả khoảng và phạm
 * vi), không đổi khi lọc. Với quản lý, số này còn gồm lượt của chính họ, trong khi danh sách bên dưới đã bỏ dòng đó.
 */
export function AttentionFilter({ value, summary, onChange }: AttentionFilterProps) {
  return (
    <div role="group" aria-label="Lọc danh sách cần chú ý theo trạng thái" className="flex flex-wrap gap-2">
      {OPTIONS.map((option) => {
        const selected = value === option.value
        return (
          <button
            key={option.value || 'default'}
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
