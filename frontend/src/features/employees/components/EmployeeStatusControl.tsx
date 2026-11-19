import { useState } from 'react'

import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { getErrorMessage } from '@/lib/api/errors'

import { useUpdateEmployee } from '../hooks'
import type { Employee } from '../types'

interface EmployeeStatusControlProps {
  employee: Employee
  /** Đây là chính người đang đăng nhập: backend chặn tự đổi trạng thái nên không cho thao tác. */
  isSelf: boolean
  /** Form còn thay đổi chưa lưu: đổi trạng thái sẽ đóng form và mất chúng nên chặn trước. */
  hasUnsavedChanges: boolean
  /** Gọi khi đổi trạng thái xong, kèm câu thông báo cho danh sách. */
  onChanged: (notice: string) => void
}

/**
 * Vô hiệu hóa / kích hoạt lại nhân viên. Vô hiệu hóa có bước xác nhận ngay tại chỗ nói rõ hậu quả; kích hoạt lại
 * dễ hoàn tác và vô hại nên bấm là làm. Đổi trạng thái là thao tác riêng (PATCH chỉ có `status`), không lẫn vào nút Lưu.
 */
export function EmployeeStatusControl({ employee, isSelf, hasUnsavedChanges, onChanged }: EmployeeStatusControlProps) {
  const update = useUpdateEmployee()
  const [confirming, setConfirming] = useState(false)
  const active = employee.status === 'active'

  function change(status: 'active' | 'inactive') {
    update.mutate(
      { id: employee.id, input: { status } },
      {
        onSuccess: () =>
          onChanged(
            status === 'inactive'
              ? `Đã vô hiệu hóa tài khoản của ${employee.full_name}.`
              : `Đã kích hoạt lại tài khoản của ${employee.full_name}.`,
          ),
      },
    )
  }

  return (
    <section aria-labelledby="status-title" className="flex flex-col gap-3 border-t border-line pt-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 id="status-title" className="text-label font-semibold text-ink">
          Trạng thái làm việc
        </h3>
        <ActiveStateLabel active={active} activeText="Đang làm việc" inactiveText="Đã nghỉ" />
      </div>

      {isSelf ? (
        <p className="max-w-prose text-meta text-ink-muted">
          Bạn không thể tự vô hiệu hóa tài khoản của chính mình. Hãy nhờ một quản trị viên khác nếu cần.
        </p>
      ) : (
        <>
          {hasUnsavedChanges && (
            <p className="max-w-prose text-meta text-ink-muted">
              Hãy lưu hoặc hủy các thay đổi ở trên trước khi đổi trạng thái.
            </p>
          )}

          {active && !confirming && (
            <div>
              <Button variant="secondary" disabled={hasUnsavedChanges} onClick={() => setConfirming(true)}>
                Vô hiệu hóa tài khoản
              </Button>
            </div>
          )}

          {active && confirming && (
            <div className="flex flex-col gap-3 rounded-md bg-warning-soft px-4 py-3 text-warning">
              <p className="max-w-prose text-label font-medium">Vô hiệu hóa tài khoản của {employee.full_name}?</p>
              <ul className="max-w-prose list-disc pl-5 text-meta">
                <li>Họ không đăng nhập được nữa.</li>
                <li>Họ không còn nhận email nhắc check-in.</li>
                <li>Hồ sơ và lịch sử vẫn được giữ; bạn có thể kích hoạt lại bất cứ lúc nào.</li>
              </ul>
              <div className="flex flex-wrap gap-2">
                <Button loading={update.isPending} onClick={() => change('inactive')}>
                  Xác nhận vô hiệu hóa
                </Button>
                <Button variant="ghost" disabled={update.isPending} onClick={() => setConfirming(false)}>
                  Giữ nguyên
                </Button>
              </div>
            </div>
          )}

          {!active && (
            <div className="flex flex-col items-start gap-2">
              <p className="max-w-prose text-meta text-ink-muted">
                Tài khoản đang bị vô hiệu hóa. Kích hoạt lại để họ đăng nhập và nhận nhắc check-in trở lại.
              </p>
              <Button loading={update.isPending} disabled={hasUnsavedChanges} onClick={() => change('active')}>
                Kích hoạt lại tài khoản
              </Button>
            </div>
          )}

          {update.isError && (
            <InlineAlert hint="Trạng thái chưa được đổi. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn.">
              {getErrorMessage(update.error)}
            </InlineAlert>
          )}
        </>
      )}
    </section>
  )
}
