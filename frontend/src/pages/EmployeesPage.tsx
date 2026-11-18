import { PageHeader } from '@/components/ui/PageHeader'
import { EmployeeListView } from '@/features/employees'

/** Trang danh sách nhân viên (HR/ADMIN toàn công ty, MANAGER chỉ nhóm của mình). */
export function EmployeesPage() {
  return (
    <>
      <PageHeader title="Nhân viên" description="Tra cứu hồ sơ nhân viên theo phạm vi quyền của bạn." />
      <EmployeeListView />
    </>
  )
}
