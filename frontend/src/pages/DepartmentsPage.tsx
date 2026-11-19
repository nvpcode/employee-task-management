import { PageHeader } from '@/components/ui/PageHeader'
import { DepartmentsView } from '@/features/departments'

/** Trang phòng ban (HR/ADMIN): xem, thêm, sửa tên, lưu trữ. Form nằm trong cùng trang; nút "Thêm phòng ban" trên header. */
export function DepartmentsPage() {
  return (
    <DepartmentsView
      renderHeader={(actions) => (
        <PageHeader title="Phòng ban" description="Quản lý phòng ban của công ty." actions={actions} />
      )}
    />
  )
}
