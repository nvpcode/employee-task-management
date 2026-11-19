import { Button } from '@/components/ui/Button'
import { ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'

import type { Employee } from '../types'
import { useEmployeeReferences } from '../use-employee-references'
import { EmployeeForm } from './EmployeeForm'

interface EmployeeFormViewProps {
  employee?: Employee
  onDone: (notice: string) => void
  onCancel: () => void
}

/** Khung của form: tải dữ liệu cho các ô chọn (phòng ban, quản lý, lịch) rồi mới dựng form, có đủ trạng thái tải/lỗi. */
export function EmployeeFormView({ employee, onDone, onCancel }: EmployeeFormViewProps) {
  const references = useEmployeeReferences()

  return (
    <div className="flex flex-col gap-4">
      <div>
        <Button variant="ghost" onClick={onCancel}>
          ← Quay lại danh sách
        </Button>
      </div>
      {references.isPending ? (
        <LoadingState label="Đang tải phòng ban, quản lý và lịch làm việc…" />
      ) : references.error || !references.data ? (
        <ErrorState
          message={getErrorMessage(references.error)}
          onRetry={() => void references.refetch()}
        />
      ) : (
        <EmployeeForm employee={employee} references={references.data} onDone={onDone} onCancel={onCancel} />
      )}
    </div>
  )
}
