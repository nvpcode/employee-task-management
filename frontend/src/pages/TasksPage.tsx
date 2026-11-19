import { PageHeader } from '@/components/ui/PageHeader'
import { TasksView } from '@/features/tasks'

/** Giao việc cho nhóm và theo dõi tiến độ, việc quá hạn (quản lý/HR/ADMIN). Nút "Giao việc mới" nằm trên header. */
export function TasksPage() {
  return (
    <TasksView
      renderHeader={(actions) => (
        <PageHeader title="Công việc" description="Giao việc cho nhóm và theo dõi tiến độ, việc quá hạn." actions={actions} />
      )}
    />
  )
}
