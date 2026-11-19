import { useState, type ReactNode } from 'react'

import { Button } from '@/components/ui/Button'
import { useCurrentUser } from '@/features/auth'

import { canManageEmployees } from '../permissions'
import type { Employee } from '../types'
import { EmployeeFormView } from './EmployeeFormView'
import { EmployeeListView } from './EmployeeListView'

/** Chế độ đang mở: danh sách, form tạo mới, hoặc form sửa một nhân viên. Form thay thế danh sách ngay trong trang. */
type Mode = { kind: 'list' } | { kind: 'create' } | { kind: 'edit'; employee: Employee }

interface EmployeesViewProps {
  /**
   * Trang dựng tiêu đề và đặt `actions` vào `PageHeader`: nút "Thêm nhân viên" khi đang xem danh sách và có quyền,
   * null khi đang mở form hoặc không có quyền. View giữ chế độ và quyền nên quyết định nút; trang giữ chữ tiêu đề.
   */
  renderHeader: (actions: ReactNode) => ReactNode
}

/**
 * Màn "Nhân viên". HR/ADMIN tạo và sửa được; MANAGER chỉ xem danh sách (không có nút nào dẫn tới form,
 * và backend cũng chặn). Không cần route riêng vì form nằm trong cùng trang.
 */
export function EmployeesView({ renderHeader }: EmployeesViewProps) {
  const me = useCurrentUser()
  const canManage = canManageEmployees(me.role)
  const [mode, setMode] = useState<Mode>({ kind: 'list' })
  const [notice, setNotice] = useState<string | null>(null)
  const showForm = canManage && mode.kind !== 'list'

  const backToList = (message: string | null) => {
    setNotice(message)
    setMode({ kind: 'list' })
  }

  const openCreate = () => {
    setNotice(null)
    setMode({ kind: 'create' })
  }

  const createAction = canManage && !showForm ? <Button onClick={openCreate}>Thêm nhân viên</Button> : null

  return (
    <>
      {renderHeader(createAction)}
      {showForm ? (
        <EmployeeFormView
          employee={mode.kind === 'edit' ? mode.employee : undefined}
          onDone={backToList}
          onCancel={() => backToList(null)}
        />
      ) : (
        <EmployeeListView
          canManage={canManage}
          notice={notice}
          onDismissNotice={() => setNotice(null)}
          onCreate={openCreate}
          onEdit={(employee) => {
            setNotice(null)
            setMode({ kind: 'edit', employee })
          }}
        />
      )}
    </>
  )
}
