import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'
import { ROLE_LABELS, useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'

import {
  EMPTY_VALUES,
  buildUpdatePatch,
  toCreateInput,
  valuesFromEmployee,
  type EmployeeFormField,
  type EmployeeFormValues,
} from '../employee-form-state'
import { extractFieldErrors } from '../field-errors'
import { useCreateEmployee, useUpdateEmployee } from '../hooks'
import { assignableRoles } from '../permissions'
import { findPasswordProblem } from '../temp-password'
import type { Employee } from '../types'
import type { EmployeeReferences } from '../use-employee-references'
import { EmployeeReferenceFields } from './EmployeeReferenceFields'
import { EmployeeStatusControl } from './EmployeeStatusControl'
import { TempPasswordField } from './TempPasswordField'

interface EmployeeFormProps {
  /** Có giá trị: sửa hồ sơ này; bỏ trống: tạo nhân viên mới. */
  employee?: Employee
  references: EmployeeReferences
  /** Lưu xong (hoặc đổi trạng thái xong): quay về danh sách, kèm câu thông báo. */
  onDone: (notice: string) => void
  onCancel: () => void
}

/**
 * Form tạo/sửa nhân viên (HR/ADMIN). Khi sửa chỉ gửi các trường đã đổi. Chính người đang đăng nhập không thể đổi
 * vai trò/trạng thái của mình (backend từ chối), nên ô vai trò bị khóa và phần trạng thái chỉ có lời giải thích.
 */
export function EmployeeForm({ employee, references, onDone, onCancel }: EmployeeFormProps) {
  const me = useCurrentUser()
  const create = useCreateEmployee()
  const update = useUpdateEmployee()
  const mutation = employee ? update : create

  const initial = employee ? valuesFromEmployee(employee) : EMPTY_VALUES
  const [values, setValues] = useState<EmployeeFormValues>(initial)
  const isSelf = employee?.id === me.id

  const set = <K extends EmployeeFormField>(field: K, value: EmployeeFormValues[K]) =>
    setValues((current) => ({ ...current, [field]: value }))

  // Vai trò hiện tại luôn có trong danh sách để ô chọn hiển thị đúng, kể cả khi người sửa không được cấp vai trò đó.
  const roles = assignableRoles(me.role)
  if (employee && !roles.includes(employee.role)) roles.push(employee.role)

  const patch = employee ? buildUpdatePatch(initial, values) : {}
  const hasChanges = Object.keys(patch).length > 0
  const passwordProblem = employee ? null : findPasswordProblem(values.password)
  const missingRequired =
    values.full_name.trim() === '' ||
    values.email.trim() === '' ||
    (!employee && (values.employee_code.trim() === '' || passwordProblem !== null))

  const fieldErrors = mutation.isError ? extractFieldErrors(mutation.error) : {}

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (missingRequired) return
    if (employee) {
      if (!hasChanges) return
      update.mutate(
        { id: employee.id, input: patch },
        { onSuccess: () => onDone(`Đã lưu hồ sơ của ${values.full_name.trim()}.`) },
      )
    } else {
      create.mutate(toCreateInput(values), {
        onSuccess: () =>
          onDone(
            `Đã tạo nhân viên ${values.full_name.trim()}. Hãy chuyển mật khẩu tạm cho họ qua kênh an toàn; họ phải đổi mật khẩu ở lần đăng nhập đầu.`,
          ),
      })
    }
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-5 rounded-lg border border-line bg-surface p-4 md:p-5">
      <h2 className="text-heading font-semibold text-ink">
        {employee ? `Sửa hồ sơ ${employee.full_name}` : 'Thêm nhân viên'}
      </h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <TextField
          label="Mã nhân viên"
          required
          maxLength={32}
          disabled={Boolean(employee)}
          value={values.employee_code}
          hint={employee ? 'Mã nhân viên không đổi được sau khi tạo.' : undefined}
          error={fieldErrors.employee_code}
          onChange={(event) => set('employee_code', event.target.value)}
        />
        <TextField
          label="Họ tên"
          required
          maxLength={120}
          autoComplete="off"
          value={values.full_name}
          error={fieldErrors.full_name}
          onChange={(event) => set('full_name', event.target.value)}
        />
        <TextField
          label="Email"
          type="email"
          required
          autoComplete="off"
          value={values.email}
          hint="Dùng để đăng nhập và nhận email nhắc check-in."
          error={fieldErrors.email}
          onChange={(event) => set('email', event.target.value)}
        />
        <div className="flex flex-col gap-1.5">
          <SelectField
            label="Vai trò"
            value={values.role}
            disabled={isSelf}
            onChange={(event) => set('role', event.target.value as EmployeeFormValues['role'])}
          >
            {roles.map((role) => (
              <option key={role} value={role}>
                {ROLE_LABELS[role]}
              </option>
            ))}
          </SelectField>
          {isSelf && <p className="text-meta text-ink-muted">Bạn không thể tự đổi vai trò của chính mình.</p>}
          {fieldErrors.role && <p className="text-meta font-medium text-danger">{fieldErrors.role}</p>}
        </div>
        <EmployeeReferenceFields
          references={references}
          departmentId={values.department_id}
          managerId={values.manager_id}
          scheduleId={values.schedule_id}
          selfId={employee?.id}
          onChange={set}
        />
        <TextField
          label="Chức vụ (không bắt buộc)"
          maxLength={120}
          value={values.position}
          error={fieldErrors.position}
          onChange={(event) => set('position', event.target.value)}
        />
        <TextField
          label="Ngày vào làm (không bắt buộc)"
          type="date"
          value={values.hire_date}
          error={fieldErrors.hire_date}
          onChange={(event) => set('hire_date', event.target.value)}
        />
      </div>

      {(fieldErrors.department_id || fieldErrors.manager_id || fieldErrors.schedule_id) && (
        <p className="text-meta font-medium text-danger">
          {fieldErrors.department_id ?? fieldErrors.manager_id ?? fieldErrors.schedule_id}
        </p>
      )}

      {references.truncated && (
        <p className="max-w-prose text-meta text-ink-muted">
          Công ty có nhiều hơn 100 phòng ban, nhân viên hoặc lịch nên các ô chọn chỉ liệt kê 100 mục đầu.
        </p>
      )}

      {!employee && (
        <TempPasswordField
          value={values.password}
          onChange={(value) => set('password', value)}
          serverError={fieldErrors.password}
        />
      )}

      {mutation.isError && (
        <InlineAlert hint="Hồ sơ chưa được lưu. Sửa các ô được đánh dấu rồi thử lại.">
          {getErrorMessage(mutation.error)}
        </InlineAlert>
      )}

      <div className="flex flex-wrap gap-2">
        <Button type="submit" loading={mutation.isPending} disabled={missingRequired || (Boolean(employee) && !hasChanges)}>
          {employee ? 'Lưu thay đổi' : 'Tạo nhân viên'}
        </Button>
        <Button variant="ghost" onClick={onCancel}>
          Hủy
        </Button>
      </div>

      {employee && (
        <EmployeeStatusControl
          employee={employee}
          isSelf={isSelf}
          hasUnsavedChanges={hasChanges}
          onChanged={onDone}
        />
      )}
    </form>
  )
}
