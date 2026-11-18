import { PageHeader } from '@/components/ui/PageHeader'
import { ROLE_LABELS, useCurrentUser } from '@/features/auth'

/** Trang chủ sau đăng nhập. Xác nhận kế hoạch hôm nay, task và báo cáo sẽ xuất hiện ở đây ở Phase 2 và 4 (docs/spec.md §14). */
export function DashboardPage() {
  const me = useCurrentUser()

  return (
    <>
      <PageHeader title={`Xin chào, ${me.full_name}`} description={`${ROLE_LABELS[me.role]} · ${me.email}`} />
      <p className="max-w-prose text-label text-ink-muted">
        Chức năng “Xác nhận kế hoạch hôm nay”, danh sách công việc được giao và báo cáo sẽ có ở đây khi hoàn thành các
        giai đoạn tiếp theo.
      </p>
    </>
  )
}
