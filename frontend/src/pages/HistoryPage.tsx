import { PageHeader } from '@/components/ui/PageHeader'
import { HistoryView } from '@/features/checkins'

/** Lịch sử xác nhận kế hoạch (mọi vai trò): nhân viên xem của mình, quản lý xem nhóm, HR/ADMIN xem toàn công ty. */
export function HistoryPage() {
  return (
    <>
      <PageHeader
        title="Lịch sử xác nhận"
        description="Các lần xác nhận kế hoạch công việc, mới nhất trước, chỉ gồm các ngày đã xác nhận. Giờ hiển thị theo giờ Việt Nam."
      />
      <HistoryView />
    </>
  )
}
