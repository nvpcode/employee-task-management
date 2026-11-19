import { PageHeader } from '@/components/ui/PageHeader'
import { EmployeesView } from '@/features/employees'

/** Trang nhân viên: HR/ADMIN xem, thêm, sửa; MANAGER chỉ xem nhóm của mình. Form nằm trong cùng trang. */
export function EmployeesPage() {
  return (
    <>
      <PageHeader title="Nhân viên" description="Danh sách nhân viên bạn được phép xem." />
      <EmployeesView />
    </>
  )
}
