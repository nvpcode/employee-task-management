import { AlertCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import type { TaskSummary } from '../types'
import { DistributionRow } from './DistributionRow'
import { TaskGroupList } from './TaskGroupList'
import { TASK_STATUS_META, TASK_STATUS_ORDER } from './task-status-meta'

/** Phần công việc: phân bổ theo trạng thái, số quá hạn, rồi theo phòng ban và người phụ trách. Phản ánh tình hình hiện tại. */
export function TaskSection({ data }: { data: TaskSummary }) {
  const { totals } = data

  return (
    <section aria-labelledby="dashboard-tasks" className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="dashboard-tasks" className="text-heading font-semibold text-ink">
          Công việc
        </h2>
        <p className="text-label text-ink-muted tabular-nums">
          {totals.total === 0 ? 'Chưa có công việc nào trong phạm vi.' : `${totals.total} công việc trong phạm vi`}
        </p>
      </div>

      {totals.total > 0 && (
        <>
          <ul className="flex flex-col">
            {TASK_STATUS_ORDER.map((status) => {
              const meta = TASK_STATUS_META[status]
              return (
                <DistributionRow
                  key={status}
                  tone={meta.tone}
                  icon={meta.icon}
                  label={meta.label}
                  count={totals[status]}
                  total={totals.total}
                />
              )
            })}
          </ul>
          {/* Một câu duy nhất mang cả biểu tượng + chữ + màu: trước đây viên "Quá hạn" đứng cạnh câu "N việc… đã quá hạn"
              nói cùng một ý hai lần. Không có việc quá hạn là bình thường nên để chữ xám im lặng, không cần nhãn. */}
          <p className="text-label text-ink">
            {totals.overdue > 0 ? (
              // Cảnh Báo, không Nguy Hiểm: quá hạn là việc cần nhắc, cùng tông với trễ/quá hạn của check-in.
              <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
                <span className="tabular-nums">{totals.overdue} việc còn phải làm đã quá hạn</span>
              </StatusLabel>
            ) : (
              <span className="text-ink-muted">Không có việc nào quá hạn.</span>
            )}
          </p>
        </>
      )}

      <TaskGroupList title="Theo phòng ban" rows={data.by_department} emptyMessage="Chưa có dữ liệu theo phòng ban." />
      <TaskGroupList title="Theo người phụ trách" rows={data.by_assignee} emptyMessage="Chưa có dữ liệu theo người." />
    </section>
  )
}
