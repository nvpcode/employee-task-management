import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SelectField } from '@/components/ui/SelectField'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { TextField } from '@/components/ui/TextField'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'
import { todayInBusinessTz } from '@/lib/business-date'

import { useCreateLeave, useLeavePreview } from '../hooks'
import { DAY_PART_LABELS, LEAVE_TYPE_LABELS } from '../labels'
import type { DayPart, LeaveType } from '../types'
import { LeavePreviewLine } from './LeavePreviewLine'

/**
 * Form xin nghỉ. Nghỉ nửa ngày chỉ một ngày nên ô "đến ngày" tự bám theo "từ ngày" và bị khóa.
 * Ngày chọn được chặn từ hôm nay trở đi (trừ nghỉ ốm được xin bù, và HR/ADMIN tạo hộ); luật thật do máy chủ kiểm tra.
 */
export function LeaveRequestForm() {
  const me = useCurrentUser()
  const create = useCreateLeave()
  const [fromDate, setFromDate] = useState('')
  const [toDate, setToDate] = useState('')
  const [dayPart, setDayPart] = useState<DayPart>('full')
  const [type, setType] = useState<LeaveType>('annual')
  const [reason, setReason] = useState('')

  const singleDay = dayPart !== 'full'
  const effectiveTo = singleDay ? fromDate : toDate
  const invalidRange = fromDate !== '' && effectiveTo !== '' && effectiveTo < fromDate
  const canBackdate = type === 'sick' || me.role === 'HR' || me.role === 'ADMIN'
  const minDate = canBackdate ? undefined : todayInBusinessTz()
  const preview = useLeavePreview(fromDate, effectiveTo, dayPart)
  const noWorkingDay = preview.data?.working_days === 0

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (!fromDate || !effectiveTo || invalidRange || noWorkingDay) return
    create.mutate(
      { from_date: fromDate, to_date: effectiveTo, day_part: dayPart, type, reason: reason.trim() || null },
      {
        onSuccess: () => {
          setFromDate('')
          setToDate('')
          setDayPart('full')
          setReason('')
        },
      },
    )
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-4 rounded-lg border border-line bg-surface p-4 md:p-5">
      <h2 className="text-heading font-semibold text-ink">Xin nghỉ</h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <SelectField label="Loại nghỉ" value={type} onChange={(event) => setType(event.target.value as LeaveType)}>
          {Object.entries(LEAVE_TYPE_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </SelectField>
        <SelectField label="Phần ngày" value={dayPart} onChange={(event) => setDayPart(event.target.value as DayPart)}>
          {Object.entries(DAY_PART_LABELS).map(([value, label]) => (
            <option key={value} value={value}>
              {label}
            </option>
          ))}
        </SelectField>
        <TextField
          label="Từ ngày"
          type="date"
          required
          min={minDate}
          value={fromDate}
          hint={type === 'sick' ? 'Nghỉ ốm được xin bù cho vài ngày đã qua.' : undefined}
          onChange={(event) => setFromDate(event.target.value)}
        />
        <TextField
          label="Đến ngày"
          type="date"
          required
          min={fromDate || minDate}
          disabled={singleDay}
          value={effectiveTo}
          hint={singleDay ? 'Nghỉ nửa ngày chỉ áp dụng cho một ngày.' : undefined}
          error={invalidRange ? 'Ngày kết thúc không được trước ngày bắt đầu.' : undefined}
          onChange={(event) => setToDate(event.target.value)}
        />
      </div>

      <LeavePreviewLine from={fromDate} to={effectiveTo} dayPart={dayPart} />

      <div className="flex flex-col gap-1.5">
        <label htmlFor="leave-reason" className="text-label font-medium text-ink">
          Lý do (không bắt buộc)
        </label>
        <textarea
          id="leave-reason"
          rows={2}
          maxLength={500}
          value={reason}
          onChange={(event) => setReason(event.target.value)}
          className="w-full rounded-md border border-line bg-surface px-3 py-2 text-body text-ink"
        />
      </div>

      {create.isError && <InlineAlert hint="Đơn chưa được gửi. Kiểm tra lại ngày nghỉ rồi thử lại.">{getErrorMessage(create.error)}</InlineAlert>}
      {create.isSuccess && <SuccessNotice onDismiss={() => create.reset()}>Đã gửi đơn, đang chờ duyệt.</SuccessNotice>}

      <div>
        <Button type="submit" loading={create.isPending} disabled={!fromDate || !effectiveTo || invalidRange || noWorkingDay}>
          Gửi đơn
        </Button>
      </div>
    </form>
  )
}
