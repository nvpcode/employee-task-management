import { PageHeader } from '@/components/ui/PageHeader'
import { AuditView } from '@/features/audit'

/** Nhật ký hệ thống (chỉ ADMIN): ai đã đổi gì, và các lần đăng nhập. */
export function AuditPage() {
  return (
    <>
      <PageHeader title="Nhật ký hệ thống" description="Xem ai đã thay đổi dữ liệu và lịch sử đăng nhập. Giờ hiển thị theo giờ Việt Nam." />
      <AuditView />
    </>
  )
}
