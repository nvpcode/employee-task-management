import { useState } from 'react'

import { useCurrentUser } from '@/features/auth'

import { canManageEmployees } from '../permissions'
import type { Employee } from '../types'
import { EmployeeFormView } from './EmployeeFormView'
import { EmployeeListView } from './EmployeeListView'

/** Chế độ đang mở: danh sách, form tạo mới, hoặc form sửa một nhân viên. Form thay thế danh sách ngay trong trang. */
type Mode = { kind: 'list' } | { kind: 'create' } | { kind: 'edit'; employee: Employee }

/**
 * Màn "Nhân viên". HR/ADMIN tạo và sửa được; MANAGER chỉ xem danh sách (không có nút nào dẫn tới form,
 * và backend cũng chặn). Không cần route riêng vì form nằm trong cùng trang.
 */
export function EmployeesView() {
  const me = useCurrentUser()
  const canManage = canManageEmployees(me.role)
  const [mode, setMode] = useState<Mode>({ kind: 'list' })
  const [notice, setNotice] = useState<string | null>(null)

  const backToList = (message: string | null) => {
    setNotice(message)
    setMode({ kind: 'list' })
  }

  if (canManage && mode.kind !== 'list') {
    return (
      <EmployeeFormView
        employee={mode.kind === 'edit' ? mode.employee : undefined}
        onDone={backToList}
        onCancel={() => backToList(null)}
      />
    )
  }

  return (
    <EmployeeListView
      canManage={canManage}
      notice={notice}
      onCreate={() => {
        setNotice(null)
        setMode({ kind: 'create' })
      }}
      onEdit={(employee) => {
        setNotice(null)
        setMode({ kind: 'edit', employee })
      }}
    />
  )
}
