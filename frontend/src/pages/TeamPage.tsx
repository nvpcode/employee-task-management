import { PageHeader } from '@/components/ui/PageHeader'
import { TeamStatusView } from '@/features/checkins'

/** Trạng thái xác nhận của nhóm (quản lý) hoặc toàn công ty (HR/ADMIN). */
export function TeamPage() {
  return (
    <>
      <PageHeader title="Nhóm hôm nay" description="Ai đã xác nhận kế hoạch, ai chưa và ai trễ." />
      <TeamStatusView />
    </>
  )
}
