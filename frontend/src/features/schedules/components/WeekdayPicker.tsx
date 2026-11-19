import { WEEKDAYS } from '../labels'

interface WeekdayPickerProps {
  value: number[]
  onChange: (next: number[]) => void
  error?: string
}

/**
 * Chọn ngày làm việc trong tuần (ISO 1..7). Mỗi ngày là một ô tích có nhãn tiếng Việt; trạng thái được chọn thể hiện
 * bằng dấu tích thật của ô (không chỉ bằng màu nền). Ô cao 44px để chạm được trên điện thoại.
 */
export function WeekdayPicker({ value, onChange, error }: WeekdayPickerProps) {
  const toggle = (day: number) => {
    onChange(value.includes(day) ? value.filter((item) => item !== day) : [...value, day].sort((a, b) => a - b))
  }

  return (
    <fieldset className="flex flex-col gap-1.5">
      <legend className="mb-1.5 text-label font-medium text-ink">Ngày làm việc trong tuần</legend>
      <div className="flex flex-wrap gap-2">
        {WEEKDAYS.map(({ value: day, long }) => (
          <label
            key={day}
            className="flex h-11 cursor-pointer items-center gap-2 rounded-md border border-line bg-surface px-3 text-label text-ink has-[:checked]:border-accent has-[:checked]:bg-accent-soft md:h-10"
          >
            <input type="checkbox" checked={value.includes(day)} onChange={() => toggle(day)} className="size-4" />
            {long}
          </label>
        ))}
      </div>
      {error && <p className="text-meta font-medium text-danger">{error}</p>}
    </fieldset>
  )
}
