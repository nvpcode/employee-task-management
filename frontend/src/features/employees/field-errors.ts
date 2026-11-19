import { ApiError } from '@/lib/api/errors'

import type { EmployeeFormField } from './employee-form-state'

export type FieldErrors = Partial<Record<EmployeeFormField, string>>

const FORM_FIELDS: readonly string[] = [
  'employee_code',
  'full_name',
  'email',
  'password',
  'role',
  'department_id',
  'manager_id',
  'schedule_id',
  'position',
  'hire_date',
]

const isFormField = (value: unknown): value is EmployeeFormField =>
  typeof value === 'string' && FORM_FIELDS.includes(value)

/**
 * Gắn lỗi backend vào đúng ô nhập. Hai dạng lỗi:
 * - lỗi nghiệp vụ (trùng email/mã, tham chiếu sai, mật khẩu yếu) có `details.field` và thông báo tiếng Việt: dùng nguyên văn;
 * - lỗi kiểm tra dữ liệu của framework có `details.errors[]` với thông báo tiếng Anh: chỉ lấy tên ô, hiện câu chung bằng tiếng Việt.
 */
export function extractFieldErrors(error: unknown): FieldErrors {
  if (!(error instanceof ApiError)) return {}
  const result: FieldErrors = {}
  const { field, errors } = error.details
  if (isFormField(field)) result[field] = error.message
  if (Array.isArray(errors)) {
    for (const item of errors as Array<{ field?: unknown }>) {
      if (isFormField(item.field) && !result[item.field]) result[item.field] = 'Giá trị chưa hợp lệ, hãy kiểm tra lại.'
    }
  }
  return result
}
