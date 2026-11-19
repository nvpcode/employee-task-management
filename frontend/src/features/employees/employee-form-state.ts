import type { Role } from '@/features/auth'

import type { Employee, EmployeeCreateInput, EmployeeUpdateInput } from './types'

/** Giá trị các ô của form (mọi ô là chuỗi để gắn thẳng vào input); tên khóa trùng tên trường của API. */
export interface EmployeeFormValues {
  employee_code: string
  full_name: string
  email: string
  password: string
  role: Role
  department_id: string
  manager_id: string
  schedule_id: string
  position: string
  hire_date: string
}

export type EmployeeFormField = keyof EmployeeFormValues

export const EMPTY_VALUES: EmployeeFormValues = {
  employee_code: '',
  full_name: '',
  email: '',
  password: '',
  role: 'EMPLOYEE',
  department_id: '',
  manager_id: '',
  schedule_id: '',
  position: '',
  hire_date: '',
}

/** Giá trị ban đầu khi sửa; mật khẩu không bao giờ có sẵn. */
export function valuesFromEmployee(employee: Employee): EmployeeFormValues {
  return {
    employee_code: employee.employee_code,
    full_name: employee.full_name,
    email: employee.email,
    password: '',
    role: employee.role,
    department_id: employee.department_id ?? '',
    manager_id: employee.manager_id ?? '',
    schedule_id: employee.schedule_id ?? '',
    position: employee.position ?? '',
    hire_date: employee.hire_date ?? '',
  }
}

const emptyToNull = (value: string): string | null => (value.trim() === '' ? null : value.trim())

export function toCreateInput(values: EmployeeFormValues): EmployeeCreateInput {
  return {
    employee_code: values.employee_code.trim(),
    full_name: values.full_name.trim(),
    email: values.email.trim(),
    password: values.password,
    role: values.role,
    department_id: emptyToNull(values.department_id),
    manager_id: emptyToNull(values.manager_id),
    schedule_id: emptyToNull(values.schedule_id),
    position: emptyToNull(values.position),
    hire_date: emptyToNull(values.hire_date),
  }
}

/** Các trường tùy chọn: được phép gửi `null` để xóa giá trị. */
const OPTIONAL_FIELDS = ['department_id', 'manager_id', 'schedule_id', 'position', 'hire_date'] as const

/**
 * So form với giá trị ban đầu, chỉ trả các trường đã đổi (PATCH một phần). Gửi cả trường không đổi sẽ làm
 * backend ghi nhật ký thay đổi thừa và có thể vấp quy tắc không liên quan (ví dụ tự đổi vai trò của chính mình).
 * Mã nhân viên không nằm trong patch vì backend không cho đổi.
 */
export function buildUpdatePatch(initial: EmployeeFormValues, current: EmployeeFormValues): EmployeeUpdateInput {
  const patch: EmployeeUpdateInput = {}
  const fullName = current.full_name.trim()
  if (fullName !== initial.full_name.trim()) patch.full_name = fullName
  const email = current.email.trim().toLowerCase()
  if (email !== initial.email.trim().toLowerCase()) patch.email = email
  if (current.role !== initial.role) patch.role = current.role
  for (const field of OPTIONAL_FIELDS) {
    const next = emptyToNull(current[field])
    if (next !== emptyToNull(initial[field])) patch[field] = next
  }
  return patch
}
