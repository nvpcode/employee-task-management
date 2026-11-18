import { PageHeader } from '@/components/ui/PageHeader'
import { ROLE_LABELS, useCurrentUser } from '@/features/auth'

/** Trang chủ sau đăng nhập. Số liệu check-in/task sẽ được thêm ở Phase 2 và 4 (docs/spec.md §14). */
export function DashboardPage() {
  const me = useCurrentUser()

  return (
    <>
      <PageHeader title={`Xin chào, ${me.full_name}`} description={`${ROLE_LABELS[me.role]} · ${me.email}`} />
      <p className="max-w-prose text-sm text-ink-muted">
        Các chức năng Công việc hôm nay, xác nhận check-in và báo cáo sẽ xuất hiện ở đây khi hoàn thành các giai đoạn
        tiếp theo.
      </p>
    </>
  )
}
