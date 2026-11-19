import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { Button } from '@/components/ui/Button'
import { CheckCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { getErrorMessage } from '@/lib/api/errors'

import { useUpdateSchedule } from '../hooks'
import { formatWeekdays } from '../labels'
import type { Schedule } from '../types'

/**
 * Một lịch làm việc kèm nút thao tác. Luật khớp backend: lịch mặc định không thể ngừng hay bỏ cờ (phải đặt lịch khác
 * làm mặc định trước); lịch đã ngừng thì bật lại trước khi đặt mặc định (ở đây ẩn nút để khỏi tạo mặc định đã ngừng).
 */
export function ScheduleRow({ schedule, onEdit }: { schedule: Schedule; onEdit: () => void }) {
  const update = useUpdateSchedule()
  const patch = (input: { is_default?: boolean; is_active?: boolean }) => update.mutate({ id: schedule.id, input })

  return (
    <li className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-start sm:justify-between md:px-5">
      <div className="min-w-0">
        <p className="text-body font-medium text-ink">{schedule.name}</p>
        <p className="mt-1 text-label text-ink-muted">
          {formatWeekdays(schedule.weekdays)} · hạn <span className="tabular-nums">{schedule.checkin_deadline}</span> ·{' '}
          {schedule.timezone}
        </p>
        <div className="mt-2 flex flex-wrap items-center gap-2">
          {schedule.is_default && (
            <StatusLabel tone="success" icon={<CheckCircleIcon className="size-4" />}>
              Lịch mặc định
            </StatusLabel>
          )}
          <ActiveStateLabel active={schedule.is_active} activeText="Đang hoạt động" inactiveText="Đã ngừng" />
        </div>
        {schedule.is_default && (
          <p className="mt-2 max-w-prose text-meta text-ink-muted">
            Muốn ngừng lịch này, hãy đặt một lịch khác làm mặc định trước.
          </p>
        )}
        {!schedule.is_active && (
          <p className="mt-2 max-w-prose text-meta text-ink-muted">
            Nhân viên đang gán lịch này đang dùng lịch mặc định thay thế.
          </p>
        )}
        {update.isError && (
          <p role="alert" className="mt-2 text-meta font-medium text-danger">
            {getErrorMessage(update.error)}
          </p>
        )}
      </div>
      <div className="flex shrink-0 flex-wrap gap-2">
        <Button variant="secondary" onClick={onEdit} disabled={update.isPending}>
          Sửa
        </Button>
        {schedule.is_active && !schedule.is_default && (
          <Button variant="secondary" loading={update.isPending} onClick={() => patch({ is_default: true })}>
            Đặt làm mặc định
          </Button>
        )}
        {!schedule.is_default &&
          (schedule.is_active ? (
            <Button variant="ghost" loading={update.isPending} onClick={() => patch({ is_active: false })}>
              Ngừng dùng
            </Button>
          ) : (
            <Button variant="ghost" loading={update.isPending} onClick={() => patch({ is_active: true })}>
              Bật lại
            </Button>
          ))}
      </div>
    </li>
  )
}
