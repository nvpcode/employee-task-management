import { useRef, useState } from 'react'

import { ActiveStateLabel } from '@/components/ui/ActiveStateLabel'
import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { InlineConfirm } from '@/components/ui/InlineConfirm'
import { ApiError, getErrorMessage } from '@/lib/api/errors'

import { useUpdateDepartment } from '../hooks'
import type { Department } from '../types'

interface DepartmentStatusControlProps {
  department: Department
  /** Form còn thay đổi chưa lưu: đổi trạng thái sẽ đóng form và mất chúng nên chặn trước. */
  hasUnsavedChanges: boolean
  onChanged: (notice: string) => void
}

/**
 * Lưu trữ / khôi phục phòng ban. Lưu trữ thay cho xóa (giữ lịch sử) và có bước xác nhận tại chỗ. Backend chặn lưu trữ
 * khi còn nhân viên đang làm việc; lỗi đó (`DEPARTMENT_HAS_ACTIVE_EMPLOYEES`) được hiện nguyên văn kèm cách xử lý.
 */
export function DepartmentStatusControl({ department, hasUnsavedChanges, onChanged }: DepartmentStatusControlProps) {
  const update = useUpdateDepartment()
  const [confirming, setConfirming] = useState(false)
  const toggleRef = useRef<HTMLSpanElement>(null)
  const errorMessage = update.isError ? getErrorMessage(update.error) : null
  const errorHint =
    update.error instanceof ApiError && update.error.code === 'DEPARTMENT_HAS_ACTIVE_EMPLOYEES'
      ? 'Chuyển hoặc vô hiệu hóa các nhân viên trong phòng ban này ở màn Nhân viên, rồi lưu trữ lại.'
      : 'Trạng thái chưa được đổi. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn.'

  // Xóa lỗi cũ khi mở/đóng khung để lỗi của lần trước không lọt sang lần xác nhận mới.
  function openConfirm() {
    update.reset()
    setConfirming(true)
  }

  function closeConfirm() {
    update.reset()
    setConfirming(false)
  }

  function change(isActive: boolean) {
    update.mutate(
      { id: department.id, input: { is_active: isActive } },
      {
        onSuccess: () =>
          onChanged(
            isActive ? `Đã khôi phục phòng ban ${department.name}.` : `Đã lưu trữ phòng ban ${department.name}.`,
          ),
      },
    )
  }

  return (
    <section aria-labelledby="department-status-title" className="flex flex-col gap-3 border-t border-line pt-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h3 id="department-status-title" className="text-label font-semibold text-ink">
          Trạng thái phòng ban
        </h3>
        <ActiveStateLabel active={department.is_active} activeText="Đang hoạt động" inactiveText="Đã lưu trữ" />
      </div>

      {hasUnsavedChanges && (
        <p className="max-w-prose text-meta text-ink-muted">Hãy lưu hoặc hủy các thay đổi ở trên trước khi đổi trạng thái.</p>
      )}

      {/* Bọc nút gốc để InlineConfirm trả focus về đây (Button không chuyển tiếp ref). */}
      <span ref={toggleRef} className="contents">
        {department.is_active && !confirming && (
          <div>
            <Button variant="secondary" disabled={hasUnsavedChanges} onClick={openConfirm}>
              Lưu trữ phòng ban
            </Button>
          </div>
        )}
      </span>

      {/* Đặt ngay dưới nút gốc (trong cùng mục) và InlineConfirm tự dời focus vào khung, nên khung luôn nằm trong vùng nhìn thấy. */}
      {department.is_active && (
        <InlineConfirm
          open={confirming}
          title={`Lưu trữ phòng ban ${department.name}?`}
          confirmLabel="Xác nhận lưu trữ"
          pending={update.isPending}
          error={errorMessage}
          errorHint={errorHint}
          onConfirm={() => change(false)}
          onCancel={closeConfirm}
          returnFocusRef={toggleRef}
        >
          <ul className="list-disc pl-5">
            <li>Phòng ban không còn xuất hiện trong ô chọn khi thêm hoặc sửa nhân viên.</li>
            <li>Chỉ lưu trữ được khi không còn nhân viên đang làm việc trong phòng ban.</li>
            <li>Bạn có thể khôi phục phòng ban bất cứ lúc nào.</li>
          </ul>
        </InlineConfirm>
      )}

      {!department.is_active && (
        <div className="flex flex-col items-start gap-2">
          <p className="max-w-prose text-meta text-ink-muted">
            Phòng ban đã được lưu trữ. Khôi phục để xếp nhân viên vào phòng ban này trở lại.
          </p>
          <Button loading={update.isPending} disabled={hasUnsavedChanges} onClick={() => change(true)}>
            Khôi phục phòng ban
          </Button>
        </div>
      )}

      {/* Lỗi của lần xác nhận hiện trong khung; ở đây chỉ còn lỗi khi khung đóng (khôi phục). */}
      {!confirming && errorMessage && <InlineAlert hint={errorHint}>{errorMessage}</InlineAlert>}
    </section>
  )
}
