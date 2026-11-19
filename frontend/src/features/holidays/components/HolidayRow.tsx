import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { getErrorMessage } from '@/lib/api/errors'
import { formatLongDate } from '@/lib/business-date'

import { useDeleteHoliday } from '../hooks'
import type { Holiday } from '../types'

/** Một ngày lễ; xóa có bước xác nhận ngay tại chỗ vì xóa là mất hẳn (không có hoàn tác). */
export function HolidayRow({ holiday }: { holiday: Holiday }) {
  const remove = useDeleteHoliday()
  const [confirming, setConfirming] = useState(false)

  return (
    <li className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-start sm:justify-between md:px-5">
      <div className="min-w-0">
        <p className="text-body font-medium text-ink">{holiday.name}</p>
        <p className="mt-1 text-label capitalize text-ink-muted tabular-nums">{formatLongDate(holiday.date)}</p>
        {remove.isError && (
          <p role="alert" className="mt-2 text-meta font-medium text-danger">
            {getErrorMessage(remove.error)}
          </p>
        )}
      </div>
      {confirming ? (
        <div className="flex w-full flex-col gap-2 sm:w-64">
          <p className="text-label text-ink">Xóa ngày lễ này?</p>
          <p className="text-meta text-ink-muted">
            Ngày đó không còn được miễn check-in vì lễ (nếu thuộc lịch làm việc). Check-in đã xác nhận không bị ảnh hưởng.
          </p>
          <div className="flex gap-2">
            <Button variant="secondary" loading={remove.isPending} onClick={() => remove.mutate(holiday.id)}>
              Xóa ngày lễ
            </Button>
            <Button variant="ghost" onClick={() => setConfirming(false)} disabled={remove.isPending}>
              Giữ lại
            </Button>
          </div>
        </div>
      ) : (
        <div className="shrink-0">
          <Button variant="ghost" onClick={() => setConfirming(true)}>
            Xóa
          </Button>
        </div>
      )}
    </li>
  )
}
