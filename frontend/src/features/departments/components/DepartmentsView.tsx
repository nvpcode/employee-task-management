import { useState } from 'react'

import { Button } from '@/components/ui/Button'

import type { Department } from '../types'
import { DepartmentForm } from './DepartmentForm'
import { DepartmentListView } from './DepartmentListView'

/** Chế độ đang mở: danh sách, form tạo mới, hoặc form sửa một phòng ban. Form thay thế danh sách ngay trong trang. */
type Mode = { kind: 'list' } | { kind: 'create' } | { kind: 'edit'; department: Department }

/** Màn "Phòng ban" (HR/ADMIN): danh sách, tạo, sửa tên và lưu trữ. Không cần route riêng. */
export function DepartmentsView() {
  const [mode, setMode] = useState<Mode>({ kind: 'list' })
  const [notice, setNotice] = useState<string | null>(null)

  const backToList = (message: string | null) => {
    setNotice(message)
    setMode({ kind: 'list' })
  }

  if (mode.kind !== 'list') {
    return (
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
    )
  }

  return (
    <DepartmentListView
      notice={notice}
      onCreate={() => {
        setNotice(null)
        setMode({ kind: 'create' })
      }}
      onEdit={(department) => {
        setNotice(null)
        setMode({ kind: 'edit', department })
      }}
    />
  )
}
