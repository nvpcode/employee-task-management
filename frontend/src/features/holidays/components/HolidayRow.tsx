import { useRef, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineConfirm } from '@/components/ui/InlineConfirm'
import { getErrorMessage } from '@/lib/api/errors'
import { formatLongDate } from '@/lib/business-date'

import { useDeleteHoliday } from '../hooks'
import type { Holiday } from '../types'

/** Một ngày lễ; xóa có bước xác nhận ngay tại chỗ vì xóa là mất hẳn (không có hoàn tác). */
export function HolidayRow({ holiday }: { holiday: Holiday }) {
  const remove = useDeleteHoliday()
  const [confirming, setConfirming] = useState(false)
  const triggerRef = useRef<HTMLDivElement>(null)

  return (
    <li className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-start sm:justify-between md:px-5">
      <div className="min-w-0">
        <p className="text-body font-medium text-ink">{holiday.name}</p>
        <p className="mt-1 text-label capitalize text-ink-muted tabular-nums">{formatLongDate(holiday.date)}</p>
      </div>
      <div className="flex shrink-0 flex-col">
        <div ref={triggerRef}>
          {!confirming && (
            <Button
              variant="ghost"
              onClick={() => {
                remove.reset()
                setConfirming(true)
              }}
            >
              Xóa
            </Button>
          )}
        </div>
        <InlineConfirm
          open={confirming}
          title={`Xóa ngày lễ “${holiday.name}”?`}
          confirmLabel="Xóa ngày lễ"
          pending={remove.isPending}
          error={remove.isError ? getErrorMessage(remove.error) : null}
          errorHint="Ngày lễ chưa bị xóa. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn."
          onConfirm={() => remove.mutate(holiday.id)}
          onCancel={() => {
            remove.reset()
            setConfirming(false)
          }}
          returnFocusRef={triggerRef}
          className="w-full sm:w-80"
        >
          Ngày đó không còn được miễn check-in vì lễ (nếu thuộc lịch làm việc). Check-in đã xác nhận không bị ảnh hưởng.
        </InlineConfirm>
      </div>
    </li>
  )
}
