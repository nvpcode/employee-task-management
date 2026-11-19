import { useId, useState, type ChangeEvent } from 'react'

interface TimeField24Props {
  /** Nhãn hiện cho mọi người, ví dụ "Giờ nhắc (24 giờ)". */
  label: string
  /** Tên riêng cho trình đọc màn hình, ví dụ "Giờ nhắc “Nhắc lần 1”"; hai ô sẽ đọc là "<tên>: giờ" và "<tên>: phút". */
  accessibleName: string
  /** Giá trị ban đầu `HH:MM`. Muốn đặt lại ô thì đổi `key` ở nơi dùng. */
  initialValue: string
  /** Gọi mỗi lần gõ: chuỗi `HH:MM` khi cả hai ô hợp lệ, `null` khi chưa hợp lệ. */
  onChange: (value: string | null) => void
}

const ERROR_TEXT = 'Nhập giờ từ 00 đến 23 và phút từ 00 đến 59.'

/** Chuyển hai chuỗi gõ tay thành `HH:MM`; chấp nhận "9" thành "09". Trả null nếu không hợp lệ. */
function toHhmm(hourText: string, minuteText: string): string | null {
  if (!/^\d{1,2}$/.test(hourText) || !/^\d{1,2}$/.test(minuteText)) return null
  const hour = Number(hourText)
  const minute = Number(minuteText)
  if (hour > 23 || minute > 59) return null
  return `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}`
}

/**
 * Ô nhập giờ 24 giờ cố định (hai ô số: giờ và phút). Không dùng `<input type="time">` vì trình duyệt tự hiện AM/PM theo
 * ngôn ngữ máy, trong khi hệ thống chỉ dùng 24 giờ. Lỗi hiện ngay tại ô sau khi người dùng bắt đầu gõ; rời ô thì tự
 * thêm số 0 đứng đầu ("9" thành "09").
 */
export function TimeField24({ label, accessibleName, initialValue, onChange }: TimeField24Props) {
  const id = useId()
  const [hour, setHour] = useState(initialValue.slice(0, 2))
  const [minute, setMinute] = useState(initialValue.slice(3, 5))
  // Chỉ báo lỗi sau khi người dùng đã đụng vào ô, để lúc mới hiện không có chữ đỏ.
  const [touched, setTouched] = useState(false)
  const invalid = touched && toHhmm(hour, minute) === null
  const errorId = `${id}-error`

  function handle(setter: (text: string) => void, other: string, isHour: boolean) {
    return (event: ChangeEvent<HTMLInputElement>) => {
      // Bỏ ký tự không phải số ngay khi gõ; tối đa hai chữ số.
      const text = event.target.value.replace(/\D/g, '').slice(0, 2)
      setter(text)
      setTouched(true)
      onChange(isHour ? toHhmm(text, other) : toHhmm(other, text))
    }
  }

  function pad(text: string, setter: (text: string) => void) {
    if (text.length === 1) setter(`0${text}`)
  }

  const inputClass = `h-11 w-16 rounded-md border bg-surface px-2 text-center text-body text-ink tabular-nums md:h-10 ${
    invalid ? 'border-danger' : 'border-line'
  }`

  return (
    <div role="group" aria-label={accessibleName} className="flex flex-col gap-1.5">
      <span className="text-label font-medium text-ink">{label}</span>
      <div className="flex items-center gap-2 text-label text-ink-muted">
        <input
          type="text"
          inputMode="numeric"
          autoComplete="off"
          maxLength={2}
          value={hour}
          aria-label={`${accessibleName}: giờ`}
          aria-invalid={invalid || undefined}
          aria-describedby={invalid ? errorId : undefined}
          onChange={handle(setHour, minute, true)}
          onBlur={() => pad(hour, setHour)}
          className={inputClass}
        />
        <span aria-hidden="true">giờ</span>
        <input
          type="text"
          inputMode="numeric"
          autoComplete="off"
          maxLength={2}
          value={minute}
          aria-label={`${accessibleName}: phút`}
          aria-invalid={invalid || undefined}
          aria-describedby={invalid ? errorId : undefined}
          onChange={handle(setMinute, hour, false)}
          onBlur={() => pad(minute, setMinute)}
          className={inputClass}
        />
        <span aria-hidden="true">phút</span>
      </div>
      {invalid && (
        <p id={errorId} className="text-meta font-medium text-danger">
          {ERROR_TEXT}
        </p>
      )}
    </div>
  )
}
