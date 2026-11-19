import { useState, type ReactNode } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useTasks } from '../hooks'
import type { Task, TaskFilters } from '../types'
import { useAssigneeOptions } from '../use-assignee-options'
import { TaskFilterBar } from './TaskFilterBar'
import { TaskForm } from './TaskForm'
import { TaskRows } from './TaskRows'
import { TaskTable } from './TaskTable'

const PAGE_SIZE = 20

const NO_FILTERS: TaskFilters = { q: '', assigneeId: '', status: '', priority: '', overdueOnly: false }

/** Form đang mở: không có, giao việc mới, hoặc sửa một task (giữ cả task để form có giá trị gốc để so sánh). */
type Panel = { kind: 'closed' } | { kind: 'create' } | { kind: 'edit'; task: Task }

interface TasksViewProps {
  /**
   * Trang dựng tiêu đề và đặt `actions` (nút "Giao việc mới", hoặc null khi form đang mở) vào `PageHeader`. View giữ
   * trạng thái form nên quyết định nút; trang giữ chữ tiêu đề, để nút chính mọi màn nằm cùng một chỗ trên header.
   */
  renderHeader: (actions: ReactNode) => ReactNode
}

/**
 * Màn "Công việc" cho quản lý/HR/ADMIN: giao việc, lọc, theo dõi tiến độ và quá hạn của nhóm.
 * Phạm vi dữ liệu do backend giới hạn theo vai trò; giao diện không tự suy ra quyền sửa mà hiện lỗi backend nếu bị từ chối.
 */
export function TasksView({ renderHeader }: TasksViewProps) {
  const [filters, setFilters] = useState<TaskFilters>(NO_FILTERS)
  const [page, setPage] = useState(1)
  const [panel, setPanel] = useState<Panel>({ kind: 'closed' })
  const [notice, setNotice] = useState<string | null>(null)
  const debouncedQuery = useDebouncedValue(filters.q)
  const assignees = useAssigneeOptions()

  const hasFilters =
    filters.q.trim() !== '' ||
    filters.assigneeId !== '' ||
    filters.status !== '' ||
    filters.priority !== '' ||
    filters.overdueOnly

  const { data, error, isPending, refetch } = useTasks(
    { ...filters, q: debouncedQuery },
    { page, limit: PAGE_SIZE },
  )

  const changeFilters = (changes: Partial<TaskFilters>) => {
    setFilters((current) => ({ ...current, ...changes }))
    setPage(1) // đổi bộ lọc thì về trang đầu
  }

  const clearFilters = () => {
    setFilters(NO_FILTERS)
    setPage(1)
  }

  const openPanel = (next: Panel) => {
    setNotice(null)
    setPanel(next)
  }

  const handleSaved = (message: string) => {
    setPanel({ kind: 'closed' })
    setNotice(message)
  }

  // Đang mở form tạo/sửa thì ẩn nút chính để không có hai lối vào cùng một form.
  const createAction =
    panel.kind === 'closed' ? <Button onClick={() => openPanel({ kind: 'create' })}>Giao việc mới</Button> : null

  return (
    <>
      {renderHeader(createAction)}
      <section>
        {notice && (
          <SuccessNotice className="mb-5" onDismiss={() => setNotice(null)}>
            {notice}
          </SuccessNotice>
        )}

        {panel.kind !== 'closed' && (
          <TaskForm
            // key đổi theo task để chuyển từ sửa việc này sang việc khác thì form được dựng lại từ đầu.
            key={panel.kind === 'edit' ? panel.task.id : 'create'}
            task={panel.kind === 'edit' ? panel.task : undefined}
            onSaved={handleSaved}
            onCancel={() => setPanel({ kind: 'closed' })}
          />
        )}

        <TaskFilterBar filters={filters} assignees={assignees.options} onChange={changeFilters} />

        {isPending ? (
          <LoadingState label="Đang tải công việc…" />
        ) : error ? (
          <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
        ) : !data || data.items.length === 0 ? (
          <EmptyState
            message={
              hasFilters
                ? 'Không có công việc nào khớp bộ lọc hiện tại.'
                : 'Chưa có công việc nào trong phạm vi của bạn. Bấm "Giao việc mới" để tạo việc đầu tiên.'
            }
            action={
              hasFilters ? (
                <Button variant="secondary" onClick={clearFilters}>
                  Xóa bộ lọc
                </Button>
              ) : undefined
            }
          />
        ) : (
          <>
            <p aria-live="polite" className="mb-3 text-label text-ink-muted">
              {data.total} công việc
            </p>
            <div className="hidden md:block">
              <TaskTable tasks={data.items} onEdit={(task) => openPanel({ kind: 'edit', task })} />
            </div>
            <div className="md:hidden">
              <TaskRows tasks={data.items} onEdit={(task) => openPanel({ kind: 'edit', task })} />
            </div>
            <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
          </>
        )}
      </section>
    </>
  )
}
