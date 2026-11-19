import { PageHeader } from '@/components/ui/PageHeader'
import { TasksView } from '@/features/tasks'

/** Giao việc cho nhóm và theo dõi tiến độ, việc quá hạn (quản lý/HR/ADMIN). */
export function TasksPage() {
  return (
    <>
      <PageHeader title="Công việc" description="Giao việc cho nhóm và theo dõi tiến độ, việc quá hạn." />
      <TasksView />
    </>
  )
}
