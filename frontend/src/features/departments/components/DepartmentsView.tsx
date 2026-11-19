import { useState, type ReactNode } from 'react'

import { Button } from '@/components/ui/Button'

import type { Department } from '../types'
import { DepartmentForm } from './DepartmentForm'
import { DepartmentListView } from './DepartmentListView'

/** Chế độ đang mở: danh sách, form tạo mới, hoặc form sửa một phòng ban. Form thay thế danh sách ngay trong trang. */
type Mode = { kind: 'list' } | { kind: 'create' } | { kind: 'edit'; department: Department }

interface DepartmentsViewProps {
  /**
   * Trang dựng tiêu đề và đặt `actions` vào `PageHeader`: nút "Thêm phòng ban" khi đang xem danh sách, null khi đang
   * mở form. View giữ chế độ nên quyết định nút; trang giữ chữ tiêu đề.
   */
  renderHeader: (actions: ReactNode) => ReactNode
}

/** Màn "Phòng ban" (HR/ADMIN): danh sách, tạo, sửa tên và lưu trữ. Không cần route riêng. */
export function DepartmentsView({ renderHeader }: DepartmentsViewProps) {
  const [mode, setMode] = useState<Mode>({ kind: 'list' })
  const [notice, setNotice] = useState<string | null>(null)

  const backToList = (message: string | null) => {
    setNotice(message)
    setMode({ kind: 'list' })
  }

  const openCreate = () => {
    setNotice(null)
    setMode({ kind: 'create' })
  }

  const createAction = mode.kind === 'list' ? <Button onClick={openCreate}>Thêm phòng ban</Button> : null

  return (
    <>
      {renderHeader(createAction)}
      {mode.kind !== 'list' ? (
        <div className="flex flex-col gap-4">
          <div>
            <Button variant="ghost" onClick={() => backToList(null)}>
              ← Quay lại danh sách
            </Button>
          </div>
          <DepartmentForm
            department={mode.kind === 'edit' ? mode.department : undefined}
            onDone={backToList}
            onCancel={() => backToList(null)}
          />
        </div>
      ) : (
        <DepartmentListView
          notice={notice}
          onDismissNotice={() => setNotice(null)}
          onCreate={openCreate}
          onEdit={(department) => {
            setNotice(null)
            setMode({ kind: 'edit', department })
          }}
        />
      )}
    </>
  )
}
