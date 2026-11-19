import { useState } from 'react'

import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { PageHeader } from '@/components/ui/PageHeader'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { getErrorMessage } from '@/lib/api/errors'
import { formatLongDate } from '@/lib/business-date'
import { QuickAddTask, TaskItem, type Task, type TaskStatus } from '@/features/tasks'

import { useMinutesToDeadline, useToday } from '../hooks'
import type { Today } from '../types'
import { ConfirmBar } from './ConfirmBar'
import { DayStatusCard } from './DayStatusCard'

/** Màn "Hôm nay": trạng thái xác nhận, danh sách việc có hiệu lực và nút xác nhận kế hoạch (docs/spec.md §3.5). */
export function TodayView() {
  const today = useToday()

  if (today.isPending) return <LoadingState label="Đang tải việc hôm nay…" />
  if (today.isError) {
    return <ErrorState message={getErrorMessage(today.error)} onRetry={() => void today.refetch()} />
  }
  return <TodayContent today={today.data} receivedAt={today.dataUpdatedAt} />
}

function TodayContent({ today, receivedAt }: { today: Today; receivedAt: number }) {
  const minutesLeft = useMinutesToDeadline(today.now, today.deadline_at, receivedAt)
  const [notice, setNotice] = useState('')
  const awaitingConfirm = today.status === 'not_checked_in'

  // Việc hoàn thành sẽ biến khỏi danh sách (chỉ việc còn phải làm mới có hiệu lực), nên báo lại để người dùng không tưởng mất việc.
  const handleStatusChanged = (task: Task, status: TaskStatus) => {
    setNotice(status === 'done' ? `Đã hoàn thành: ${task.title}` : '')
  }

  return (
    <>
      <PageHeader title="Hôm nay" description={formatLongDate(today.business_date)} />

      <div className="flex flex-col gap-4">
        <DayStatusCard today={today} minutesLeft={minutesLeft} />

        <section aria-labelledby="today-tasks" className="rounded-lg border border-line bg-surface">
          <h2 id="today-tasks" className="border-b border-line px-4 py-3 text-heading font-semibold text-ink md:px-5">
            Việc hôm nay
            {today.tasks.length > 0 && (
              <span className="ml-2 text-label font-medium text-ink-muted tabular-nums">{today.tasks.length}</span>
            )}
          </h2>

          {notice && (
            <div className="border-b border-line px-4 py-3 md:px-5">
              <SuccessNotice onDismiss={() => setNotice('')}>{notice}</SuccessNotice>
            </div>
          )}

          {today.tasks.length === 0 ? (
            <div className="p-4 md:p-5">
              <EmptyState message="Hôm nay chưa có việc nào được giao. Bạn vẫn có thể thêm việc cá nhân bên dưới." />
            </div>
          ) : (
            <ul className="divide-y divide-line-soft">
              {today.tasks.map((task) => (
                <TaskItem key={task.id} task={task} onStatusChanged={handleStatusChanged} />
              ))}
            </ul>
          )}

          <div className="border-t border-line">
            <QuickAddTask />
          </div>
        </section>

        {awaitingConfirm && <ConfirmBar />}
      </div>
    </>
  )
}
