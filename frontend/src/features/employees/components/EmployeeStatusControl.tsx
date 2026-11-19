import { useRef, useState } from 'react'

import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { InlineConfirm } from '@/components/ui/InlineConfirm'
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
  const toggleRef = useRef<HTMLSpanElement>(null)
  const active = employee.status === 'active'
  const errorMessage = update.isError ? getErrorMessage(update.error) : null
  const errorHint = 'Trạng thái chưa được đổi. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn.'

  // Xóa lỗi cũ khi mở/đóng khung để lỗi của lần trước không lọt sang lần xác nhận mới.
  function openConfirm() {
    update.reset()
    setConfirming(true)
  }

  function closeConfirm() {
    update.reset()
    setConfirming(false)
  }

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
        <ActiveStateLabel active={active} activeText="Đang làm việc" inactiveText="Ngừng hoạt động" />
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

          {/* Bọc nút gốc để InlineConfirm trả focus về đây (Button không chuyển tiếp ref). */}
          <span ref={toggleRef} className="contents">
            {active && !confirming && (
              <div>
                <Button variant="secondary" disabled={hasUnsavedChanges} onClick={openConfirm}>
                  Vô hiệu hóa tài khoản
                </Button>
              </div>
            )}
          </span>

          {/* Đặt ngay dưới nút gốc (trong cùng mục) và InlineConfirm tự dời focus vào khung, nên khung luôn nằm trong vùng nhìn thấy. */}
          {active && (
            <InlineConfirm
              open={confirming}
              title={`Vô hiệu hóa tài khoản của ${employee.full_name}?`}
              confirmLabel="Xác nhận vô hiệu hóa"
              pending={update.isPending}
              error={errorMessage}
              errorHint={errorHint}
              onConfirm={() => change('inactive')}
              onCancel={closeConfirm}
              returnFocusRef={toggleRef}
            >
              <ul className="list-disc pl-5">
                <li>Họ không đăng nhập được nữa.</li>
                <li>Họ không còn nhận email nhắc check-in.</li>
                <li>Hồ sơ và lịch sử vẫn được giữ; bạn có thể kích hoạt lại bất cứ lúc nào.</li>
              </ul>
            </InlineConfirm>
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

          {/* Lỗi của lần xác nhận hiện trong khung; ở đây chỉ còn lỗi khi khung đóng (kích hoạt lại). */}
          {!confirming && errorMessage && <InlineAlert hint={errorHint}>{errorMessage}</InlineAlert>}
        </>
      )}
    </section>
  )
}
