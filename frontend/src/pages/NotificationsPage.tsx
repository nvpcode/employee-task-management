import { PageHeader } from '@/components/ui/PageHeader'
import { NotificationsView } from '@/features/notifications'

/** Nhật ký email nhắc check-in: kết quả gửi, thông báo thất bại cần xử lý và (ADMIN) quy tắc nhắc. */
export function NotificationsPage() {
  return (
    <>
      <PageHeader title="Nhật ký email" description="Theo dõi email nhắc xác nhận kế hoạch đã gửi đi, thất bại hay còn chờ." />
      <NotificationsView />
    </>
  )
}
