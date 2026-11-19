import { PageHeader } from '@/components/ui/PageHeader'
import { DashboardView } from '@/features/dashboard'

/** Tổng quan check-in và công việc cho quản lý (nhóm của mình) và HR/ADMIN (toàn công ty). */
export function DashboardPage() {
  return (
    <>
      <PageHeader title="Tổng quan" description="Ai đã xác nhận kế hoạch, ai chưa và tình hình công việc." />
      <DashboardView />
    </>
  )
}
