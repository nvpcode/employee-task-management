import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'

import { useCreateSchedule, useUpdateSchedule } from '../hooks'
import { DEFAULT_DEADLINE, DEFAULT_TIMEZONE, formatTimezone, TIMEZONE_OPTIONS } from '../labels'
import type { Schedule } from '../types'
import { WeekdayPicker } from './WeekdayPicker'

interface ScheduleFormProps {
  /** Có giá trị: sửa lịch này; bỏ trống: tạo lịch mới. */
  schedule?: Schedule
  /** Gọi khi lưu xong hoặc người dùng bấm Hủy. */
  onDone: () => void
}

/**
 * Form tạo/sửa lịch làm việc, mở nội dòng trong danh sách. Việc đặt mặc định/ngừng dùng là nút riêng trên từng dòng
 * nên khi sửa form không có hai trường đó (chỉ có ô "đặt làm mặc định" khi tạo mới).
 */
export function ScheduleForm({ schedule, onDone }: ScheduleFormProps) {
  const create = useCreateSchedule()
  const update = useUpdateSchedule()
  const mutation = schedule ? update : create

  const [name, setName] = useState(schedule?.name ?? '')
  const [weekdays, setWeekdays] = useState<number[]>(schedule?.weekdays ?? [1, 2, 3, 4, 5])
  const [timezone, setTimezone] = useState(schedule?.timezone ?? DEFAULT_TIMEZONE)
  const [deadline, setDeadline] = useState(schedule?.checkin_deadline ?? DEFAULT_DEADLINE)
  const [makeDefault, setMakeDefault] = useState(false)

  // Giữ nguyên múi giờ đã lưu dù không nằm trong danh sách gợi ý.
  const timezones: string[] = TIMEZONE_OPTIONS.some((item) => item === timezone)
    ? [...TIMEZONE_OPTIONS]
    : [timezone, ...TIMEZONE_OPTIONS]
  const noWeekday = weekdays.length === 0
  const invalid = name.trim() === '' || noWeekday || deadline === ''

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (invalid) return
    const fields = { name: name.trim(), weekdays, timezone, checkin_deadline: deadline }
    if (schedule) {
      update.mutate({ id: schedule.id, input: fields }, { onSuccess: onDone })
    } else {
      create.mutate({ ...fields, is_default: makeDefault }, { onSuccess: onDone })
    }
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-4 px-4 py-4 md:px-5">
      <h3 className="text-label font-semibold text-ink">
        {schedule ? `Sửa lịch "${schedule.name}"` : 'Lịch làm việc mới'}
      </h3>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="sm:col-span-2">
          <TextField label="Tên lịch" required maxLength={80} value={name} onChange={(event) => setName(event.target.value)} />
        </div>
        <SelectField label="Múi giờ" value={timezone} onChange={(event) => setTimezone(event.target.value)}>
          {timezones.map((zone) => (
            <option key={zone} value={zone}>
              {formatTimezone(zone)}
            </option>
          ))}
        </SelectField>
        <TextField
          label="Hạn check-in"
          type="time"
          required
          value={deadline}
          hint="Giờ theo múi giờ của lịch, dạng 24 giờ."
          onChange={(event) => setDeadline(event.target.value)}
        />
      </div>

      <WeekdayPicker
        value={weekdays}
        onChange={setWeekdays}
        error={noWeekday ? 'Chọn ít nhất một ngày làm việc.' : undefined}
      />

      {schedule && (
        <p className="max-w-prose text-meta text-ink-muted">
          Hạn và ngày làm việc mới áp dụng cho mọi ngày chưa có xác nhận check-in, kể cả hôm nay. Check-in đã xác nhận
          giữ nguyên hạn đã ghi lúc đó.
        </p>
      )}

      {!schedule && (
        <label className="flex min-h-11 items-center gap-2 text-label text-ink">
          <input
            type="checkbox"
            checked={makeDefault}
            onChange={(event) => setMakeDefault(event.target.checked)}
            className="size-4"
          />
          Đặt làm lịch mặc định (lịch mặc định hiện tại sẽ bị bỏ cờ)
        </label>
      )}

      {mutation.isError && (
        <InlineAlert hint="Lịch chưa được lưu. Kiểm tra lại các trường rồi thử lại.">
          {getErrorMessage(mutation.error)}
        </InlineAlert>
      )}

      <div className="flex gap-2">
        <Button type="submit" loading={mutation.isPending} disabled={invalid}>
          {schedule ? 'Lưu thay đổi' : 'Tạo lịch'}
        </Button>
        <Button variant="ghost" onClick={onDone}>
          Hủy
        </Button>
      </div>
    </form>
  )
}
