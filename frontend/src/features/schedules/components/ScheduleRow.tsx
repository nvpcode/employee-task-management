import { useRef, useState } from 'react'

import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { Button } from '@/components/ui/Button'
import { CheckCircleIcon } from '@/components/ui/icons'
import { InlineConfirm } from '@/components/ui/InlineConfirm'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { getErrorMessage } from '@/lib/api/errors'

import { useUpdateSchedule } from '../hooks'
import { formatTimezone, formatWeekdays } from '../labels'
import type { Schedule, ScheduleUpdateInput } from '../types'

type ScheduleAction = 'make-default' | 'deactivate' | 'reactivate'

/** Suy ra hành động từ dữ liệu vừa gửi, để chỉ nút vừa bấm hiện "Đang xử lý…" (cả dòng dùng chung một mutation). */
function actionOf(input: ScheduleUpdateInput | undefined): ScheduleAction | null {
  if (input?.is_default === true) return 'make-default'
  if (input?.is_active === false) return 'deactivate'
  if (input?.is_active === true) return 'reactivate'
  return null
}

/**
 * Một lịch làm việc kèm nút thao tác. Luật khớp backend: lịch mặc định không thể ngừng hay bỏ cờ (phải đặt lịch khác
 * làm mặc định trước); lịch đã ngừng thì bật lại trước khi đặt mặc định (ở đây ẩn nút để khỏi tạo mặc định đã ngừng).
 * Ngừng dùng đổi lịch hiệu lực của mọi nhân viên đang gán lịch này nên phải xác nhận tại chỗ; bật lại thì làm ngay.
 */
export function ScheduleRow({ schedule, onEdit }: { schedule: Schedule; onEdit: () => void }) {
  const update = useUpdateSchedule()
  const [confirmingDeactivate, setConfirmingDeactivate] = useState(false)
  const activeToggleRef = useRef<HTMLSpanElement>(null)

  const lastAction = actionOf(update.variables?.input)
  const pendingAction = update.isPending ? lastAction : null
  const errorMessage = update.isError ? getErrorMessage(update.error) : null
  const deactivateError = lastAction === 'deactivate' ? errorMessage : null
  const rowError = lastAction === 'deactivate' && confirmingDeactivate ? null : errorMessage

  function patch(input: ScheduleUpdateInput, onDone?: () => void) {
    update.mutate({ id: schedule.id, input }, { onSuccess: onDone })
  }

  return (
    <li className="flex flex-col gap-3 px-4 py-4 md:px-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0">
          <p className="text-body font-medium text-ink">{schedule.name}</p>
          <p className="mt-1 text-label text-ink-muted">
            {formatWeekdays(schedule.weekdays)} · hạn <span className="tabular-nums">{schedule.checkin_deadline}</span>{' '}
            · <span title={schedule.timezone}>{formatTimezone(schedule.timezone)}</span>
          </p>
          <div className="mt-2 flex flex-wrap items-center gap-2">
            {schedule.is_default && (
              // Dạng im lặng: "mặc định" là thông tin bình thường, không phải ngoại lệ cần để ý như "Đã ngừng".
              <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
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
          {rowError && (
            <p role="alert" className="mt-2 text-meta font-medium text-danger">
              {rowError}
            </p>
          )}
        </div>
        <div className="flex shrink-0 flex-wrap gap-2">
          <Button variant="secondary" onClick={onEdit} disabled={update.isPending}>
            Sửa
          </Button>
          {schedule.is_active && !schedule.is_default && (
            <Button
              variant="secondary"
              loading={pendingAction === 'make-default'}
              disabled={update.isPending}
              onClick={() => patch({ is_default: true })}
            >
              Đặt làm mặc định
            </Button>
          )}
          <span ref={activeToggleRef} className="contents">
            {!schedule.is_default &&
              !confirmingDeactivate &&
              (schedule.is_active ? (
                <Button
                  variant="ghost"
                  disabled={update.isPending}
                  onClick={() => {
                    update.reset()
                    setConfirmingDeactivate(true)
                  }}
                >
                  Ngừng dùng
                </Button>
              ) : (
                <Button
                  variant="ghost"
                  loading={pendingAction === 'reactivate'}
                  disabled={update.isPending}
                  onClick={() => patch({ is_active: true })}
                >
                  Bật lại
                </Button>
              ))}
          </span>
        </div>
      </div>

      <InlineConfirm
        open={confirmingDeactivate}
        title={`Ngừng dùng lịch “${schedule.name}”?`}
        confirmLabel="Xác nhận ngừng dùng"
        pending={pendingAction === 'deactivate'}
        error={deactivateError}
        errorHint="Lịch vẫn đang hoạt động. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn."
        onConfirm={() => patch({ is_active: false }, () => setConfirmingDeactivate(false))}
        onCancel={() => {
          update.reset()
          setConfirmingDeactivate(false)
        }}
        returnFocusRef={activeToggleRef}
      >
        Nhân viên đang dùng lịch này sẽ chuyển sang lịch mặc định. Bạn có thể bật lại lịch bất cứ lúc nào.
      </InlineConfirm>
    </li>
  )
}
