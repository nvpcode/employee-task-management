import { Button } from '@/components/ui/Button'
import { useCurrentUser } from '@/features/auth'

import { canModifyAccount } from '../permissions'
import type { Employee } from '../types'

/** Nút "Sửa" của một dòng. Không hiện khi vai trò của người dùng không được sửa tài khoản này (HR với ADMIN). */
export function EditEmployeeButton({ employee, onEdit }: { employee: Employee; onEdit: (employee: Employee) => void }) {
  const me = useCurrentUser()
  if (!canModifyAccount(me.role, employee.role)) return null
  return (
    <Button variant="secondary" aria-label={`Sửa hồ sơ ${employee.full_name}`} onClick={() => onEdit(employee)}>
      Sửa
    </Button>
  )
}
