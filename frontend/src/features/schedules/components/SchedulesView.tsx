import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'

import { useSchedules } from '../hooks'
import { ScheduleForm } from './ScheduleForm'
import { ScheduleRow } from './ScheduleRow'

/** Mục "Lịch làm việc": danh sách lịch, tạo mới và sửa nội dòng (một form mở tại một thời điểm). */
export function SchedulesView() {
  const { data, error, isPending, refetch } = useSchedules()
  // 'new' = đang tạo lịch mới; chuỗi khác = id lịch đang sửa; null = không mở form.
  const [openForm, setOpenForm] = useState<string | null>(null)
  const close = () => setOpenForm(null)

  return (
    <section aria-labelledby="schedules-title" className="rounded-lg border border-line bg-surface">
      {/* Cùng kiểu đầu khu với "Ngày lễ công ty" (căn đáy, thao tác bên phải) để hai khu trên trang thẳng hàng. */}
      <div className="flex flex-wrap items-end justify-between gap-3 border-b border-line px-4 py-3 md:px-5">
        <div>
          <h2 id="schedules-title" className="text-heading font-semibold text-ink">
            Lịch làm việc
          </h2>
          <p className="max-w-prose text-meta text-ink-muted">
            Nhân viên không có lịch riêng dùng lịch mặc định. Ngày không thuộc lịch thì không phải check-in.
          </p>
        </div>
        {openForm !== 'new' && <Button onClick={() => setOpenForm('new')}>Thêm lịch</Button>}
      </div>

      {openForm === 'new' && (
        <div className="border-b border-line bg-canvas">
          <ScheduleForm onDone={close} />
        </div>
      )}

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : data.items.length === 0 ? (
        <div className="p-4 md:p-5">
          <EmptyState message="Chưa có lịch làm việc nào, hệ thống đang dùng cấu hình mặc định. Hãy tạo lịch đầu tiên; lịch đó sẽ tự thành lịch mặc định." />
        </div>
      ) : (
        <ul className="divide-y divide-line-soft">
          {data.items.map((schedule) =>
            openForm === schedule.id ? (
              <li key={schedule.id} className="bg-canvas">
                <ScheduleForm schedule={schedule} onDone={close} />
              </li>
            ) : (
              <ScheduleRow key={schedule.id} schedule={schedule} onEdit={() => setOpenForm(schedule.id)} />
            ),
          )}
        </ul>
      )}
    </section>
  )
}
