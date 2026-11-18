import { PageHeader } from '@/components/ui/PageHeader'
import { LeavesView } from '@/features/leaves'

/** Xin nghỉ, theo dõi đơn của mình và (quản lý/HR) duyệt đơn của nhóm. */
export function LeavesPage() {
  return (
    <>
      <PageHeader title="Nghỉ phép" description="Xin nghỉ, theo dõi đơn của bạn và duyệt đơn của nhóm." />
      <LeavesView />
    </>
  )
}
