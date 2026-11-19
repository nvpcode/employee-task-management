import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'

import { useUpdateRule } from '../hooks'
import type { NotificationRule } from '../types'

const TIME_PATTERN = /^([01]\d|2[0-3]):[0-5]\d$/

/**
 * Một quy tắc nhắc: bật/tắt lưu ngay khi bấm; giờ chỉ lưu khi bấm "Lưu giờ" để tránh gửi từng ký tự gõ dở.
 */
export function RuleRow({ rule }: { rule: NotificationRule }) {
  const update = useUpdateRule(rule.code)
  const [draftTime, setDraftTime] = useState(rule.time)
  const timeValid = TIME_PATTERN.test(draftTime)
  const dirty = draftTime !== rule.time

  return (
    <li className="flex flex-col gap-3 px-4 py-4 md:flex-row md:items-start md:justify-between md:px-5">
      <div className="min-w-0 md:max-w-sm">
        <p className="font-medium text-ink">
          {rule.label}
          <span className="ml-2 text-meta font-normal text-ink-muted">
            {rule.enabled ? 'Đang bật' : 'Đang tắt'}
          </span>
        </p>
        <p className="mt-0.5 text-label text-ink-muted">{rule.description}</p>
        <label className="mt-2 inline-flex min-h-11 items-center gap-2 text-label font-medium text-ink md:min-h-10">
          <input
            type="checkbox"
            className="size-5"
            checked={rule.enabled}
            disabled={update.isPending}
            onChange={(event) => update.mutate({ enabled: event.target.checked })}
          />
          Bật quy tắc này
        </label>
      </div>

      <div className="flex flex-col gap-2 md:items-end">
        <div className="flex items-end gap-2">
          <div className="w-36">
            <TextField
              label="Giờ nhắc"
              type="time"
              step={60}
              value={draftTime}
              error={!timeValid && draftTime !== '' ? 'Nhập giờ dạng HH:MM.' : undefined}
              onChange={(event) => {
                setDraftTime(event.target.value)
                update.reset()
              }}
            />
          </div>
          <Button
            variant="secondary"
            loading={update.isPending}
            disabled={!dirty || !timeValid}
            onClick={() => update.mutate({ time: draftTime })}
          >
            Lưu giờ
          </Button>
        </div>
        {update.isError && (
          <p role="alert" className="text-meta font-medium text-danger">
            {getErrorMessage(update.error)}
          </p>
        )}
        {update.isSuccess && !dirty && (
          <p role="status" className="text-meta text-ink-muted">
            Đã lưu.
          </p>
        )}
      </div>
    </li>
  )
}
