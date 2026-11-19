import { PageHeader } from '@/components/ui/PageHeader'
import { EmployeesView } from '@/features/employees'

/**
 * Trang nhân viên: HR/ADMIN xem, thêm, sửa; MANAGER chỉ xem nhóm của mình. Form nằm trong cùng trang; nút
 * "Thêm nhân viên" (chỉ khi có quyền) nằm trên header.
 */
export function EmployeesPage() {
  return (
    <EmployeesView
      renderHeader={(actions) => (
        <PageHeader title="Nhân viên" description="Danh sách nhân viên bạn được phép xem." actions={actions} />
      )}
    />
  )
}
