import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'

import { useCreateHoliday } from '../hooks'

/**
 * Form thêm ngày lễ. Ô ngày bị chặn trong năm đang xem để ngày vừa thêm hiện ngay trong danh sách bên dưới.
 * Ngày đã khai báo rồi sẽ bị backend từ chối (mỗi ngày một bản ghi) và lỗi được hiển thị tại đây.
 */
export function HolidayForm({ year }: { year: number }) {
  const create = useCreateHoliday()
  const [date, setDate] = useState('')
  const [name, setName] = useState('')
  const invalid = date === '' || name.trim() === ''

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (invalid) return
    create.mutate(
      { date, name: name.trim() },
      {
        onSuccess: () => {
          setDate('')
          setName('')
        },
      },
    )
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-4 border-b border-line bg-canvas px-4 py-4 md:px-5">
      <div className="grid gap-4 sm:grid-cols-[12rem_1fr]">
        <TextField
          label="Ngày"
          type="date"
          required
          min={`${year}-01-01`}
          max={`${year}-12-31`}
          value={date}
          onChange={(event) => setDate(event.target.value)}
        />
        <TextField
          label="Tên ngày lễ"
          required
          maxLength={120}
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
      </div>

      {create.isError && (
        <InlineAlert hint="Ngày lễ chưa được thêm. Nếu ngày này đã có trong danh sách thì không cần thêm lại.">
          {getErrorMessage(create.error)}
        </InlineAlert>
      )}

      <div>
        <Button type="submit" loading={create.isPending} disabled={invalid}>
          Thêm ngày lễ
        </Button>
      </div>
    </form>
  )
}
