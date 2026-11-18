import { PageHeader } from '@/components/ui/PageHeader'
import { DepartmentListView } from '@/features/departments'

/** Trang danh sách phòng ban (HR/ADMIN). */
export function DepartmentsPage() {
  return (
    <>
      <PageHeader title="Phòng ban" description="Danh sách phòng ban của công ty." />
      <DepartmentListView />
    </>
  )
}
