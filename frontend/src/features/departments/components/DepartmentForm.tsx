import { useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { TextField } from '@/components/ui/TextField'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useCreateDepartment, useUpdateDepartment } from '../hooks'
import type { Department } from '../types'
import { DepartmentStatusControl } from './DepartmentStatusControl'

interface DepartmentFormProps {
  /** Có giá trị: sửa phòng ban này; bỏ trống: tạo mới. */
  department?: Department
  /** Lưu xong (hoặc đổi trạng thái xong): quay về danh sách, kèm câu thông báo. */
  onDone: (notice: string) => void
  onCancel: () => void
}

/**
 * Form tạo/sửa phòng ban. Mã phòng ban đặt một lần khi tạo (backend không cho đổi, và tự viết hoa) nên khi sửa chỉ
 * hiển thị. Quản lý phòng ban chưa có trên giao diện: các màn hiện tại dùng quản lý trực tiếp của từng nhân viên.
 */
export function DepartmentForm({ department, onDone, onCancel }: DepartmentFormProps) {
  const create = useCreateDepartment()
  const update = useUpdateDepartment()
  const mutation = department ? update : create

  const [code, setCode] = useState(department?.code ?? '')
  const [name, setName] = useState(department?.name ?? '')

  const trimmedName = name.trim()
  const trimmedCode = code.trim()
  const nameChanged = department ? trimmedName !== department.name : true
  const invalid = trimmedName === '' || (!department && trimmedCode.length < 2)

  // Trùng mã là lỗi của đúng ô "Mã"; các lỗi khác hiện ở thông báo chung phía dưới.
  const duplicateCode =
    mutation.error instanceof ApiError && mutation.error.code === 'DUPLICATE_UNIQUE' ? mutation.error.message : undefined

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (invalid || !nameChanged) return
    if (department) {
      update.mutate(
        { id: department.id, input: { name: trimmedName } },
        { onSuccess: () => onDone(`Đã lưu phòng ban ${trimmedName}.`) },
      )
    } else {
      create.mutate(
        { code: trimmedCode, name: trimmedName },
        { onSuccess: () => onDone(`Đã tạo phòng ban ${trimmedName}.`) },
      )
    }
  }

  return (
    <form onSubmit={submit} className="flex flex-col gap-5 rounded-lg border border-line bg-surface p-4 md:p-5">
      <h2 className="text-heading font-semibold text-ink">
        {department ? `Sửa phòng ban ${department.name}` : 'Thêm phòng ban'}
      </h2>

      <div className="grid gap-4 sm:grid-cols-2">
        <TextField
          label="Mã phòng ban"
          required
          minLength={2}
          maxLength={20}
          pattern="[A-Za-z0-9_-]+"
          autoCapitalize="characters"
          disabled={Boolean(department)}
          value={code}
          hint={
            department
              ? 'Mã phòng ban không đổi được sau khi tạo.'
              : '2 đến 20 ký tự: chữ không dấu, số, gạch ngang hoặc gạch dưới. Hệ thống tự viết hoa.'
          }
          error={duplicateCode}
          onChange={(event) => setCode(event.target.value)}
        />
        <TextField
          label="Tên phòng ban"
          required
          maxLength={120}
          value={name}
          onChange={(event) => setName(event.target.value)}
        />
      </div>

      {mutation.isError && (
        <InlineAlert hint="Phòng ban chưa được lưu. Kiểm tra lại mã và tên rồi thử lại.">
          {getErrorMessage(mutation.error)}
        </InlineAlert>
      )}

      <div className="flex flex-wrap gap-2">
        <Button type="submit" loading={mutation.isPending} disabled={invalid || (Boolean(department) && !nameChanged)}>
          {department ? 'Lưu thay đổi' : 'Tạo phòng ban'}
        </Button>
        <Button variant="ghost" onClick={onCancel}>
          Hủy
        </Button>
      </div>

      {department && (
        <DepartmentStatusControl department={department} hasUnsavedChanges={nameChanged} onChanged={onDone} />
      )}
    </form>
  )
}
