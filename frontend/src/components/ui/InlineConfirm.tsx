import { useEffect, useId, useRef, type KeyboardEvent, type ReactNode, type RefObject } from 'react'

import { Button } from './Button'
import { InlineAlert } from './InlineAlert'

interface InlineConfirmProps {
  /** Khung đang mở. Nơi dùng giữ state này và tự ẩn/hiện nút gốc. */
  open: boolean
  /** Câu hỏi ngắn, nêu đúng việc sắp làm (ví dụ "Ngừng dùng lịch “Hành chính”?"). */
  title: string
  /** Hậu quả nói bằng chữ điềm đạm: ai bị ảnh hưởng, đến khi nào, có hoàn tác được không. */
  children?: ReactNode
  /** Nhãn nút xác nhận, nêu rõ hành động ("Xác nhận tắt", "Xóa ngày lễ"). */
  confirmLabel: string
  cancelLabel?: string
  /**
   * Kiểu nút xác nhận. Mặc định `caution` vì khung này chỉ dành cho thao tác khó hoàn tác/ảnh hưởng nhiều người, không
   * được trông giống nút "Lưu" thường. Chỉ đổi sang `primary` khi xác nhận thật sự lành tính.
   */
  confirmVariant?: 'caution' | 'primary'
  /** Đang gửi yêu cầu: nút xác nhận hiện "Đang xử lý…", nút hủy bị khóa, Escape không đóng. */
  pending?: boolean
  /** Thông điệp lỗi của lần xác nhận vừa rồi (null/undefined là không có lỗi). */
  error?: string | null
  /** Dòng hướng dẫn cách thoát lỗi, hiện dưới thông điệp lỗi. */
  errorHint?: string
  onConfirm: () => void
  onCancel: () => void
  /**
   * Phần tử chứa nút đã mở khung. Khi khung đóng, focus trả về nút đầu tiên còn bấm được bên trong nó (hoặc chính nó nếu
   * là phần tử focus được). Dùng phần tử bọc thay vì ref của `Button` vì `Button` không chuyển tiếp ref, và vì sau khi
   * xác nhận, nút ở chỗ đó có thể đã đổi (ví dụ "Ngừng dùng" thành "Bật lại").
   */
  returnFocusRef?: RefObject<HTMLElement | null>
  className?: string
}

const FOCUSABLE = 'button:not([disabled]), a[href], input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])'

function focusInside(container: HTMLElement | null | undefined) {
  if (!container) return
  if (container.matches(FOCUSABLE)) {
    container.focus()
    return
  }
  container.querySelector<HTMLElement>(FOCUSABLE)?.focus()
}

/**
 * Xác nhận ngay tại chỗ cho thao tác ảnh hưởng nhiều người hoặc không hoàn tác được. Không dùng hộp thoại modal vì việc
 * này không cần chặn cả trang: khung hiện ngay cạnh nút vừa bấm, nói rõ hậu quả, có nút xác nhận và nút giữ nguyên.
 *
 * Trợ năng: `role="group"` có tên (câu hỏi) và mô tả (hậu quả); khi mở, focus dời vào khung để trình đọc màn hình đọc
 * ngay câu hỏi; Escape hoặc "Giữ nguyên" đóng khung và trả focus về chỗ cũ (`returnFocusRef`).
 */
export function InlineConfirm({
  open,
  title,
  children,
  confirmLabel,
  cancelLabel = 'Giữ nguyên',
  confirmVariant = 'caution',
  pending = false,
  error,
  errorHint,
  onConfirm,
  onCancel,
  returnFocusRef,
  className = '',
}: InlineConfirmProps) {
  const titleId = useId()
  const descriptionId = useId()
  const boxRef = useRef<HTMLDivElement>(null)
  // Nhớ trạng thái lần trước để chỉ dời focus khi khung vừa mở/vừa đóng, không giật focus ở mỗi lần render.
  const wasOpen = useRef(false)

  useEffect(() => {
    if (open && !wasOpen.current) boxRef.current?.focus()
    if (!open && wasOpen.current) focusInside(returnFocusRef?.current)
    wasOpen.current = open
  }, [open, returnFocusRef])

  if (!open) return null

  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>) {
    if (event.key === 'Escape' && !pending) {
      event.stopPropagation()
      onCancel()
    }
  }

  return (
    <div
      ref={boxRef}
      role="group"
      tabIndex={-1}
      aria-labelledby={titleId}
      aria-describedby={children ? descriptionId : undefined}
      onKeyDown={handleKeyDown}
      className={`flex flex-col gap-3 rounded-md bg-warning-soft px-4 py-3 text-warning ${className}`}
    >
      <p id={titleId} className="max-w-prose text-label font-medium">
        {title}
      </p>
      {children && (
        <div id={descriptionId} className="max-w-prose text-meta">
          {children}
        </div>
      )}
      {error && <InlineAlert hint={errorHint}>{error}</InlineAlert>}
      <div className="flex flex-wrap gap-2">
        <Button variant={confirmVariant} loading={pending} onClick={onConfirm}>
          {confirmLabel}
        </Button>
        <Button variant="ghost" disabled={pending} onClick={onCancel}>
          {cancelLabel}
        </Button>
      </div>
    </div>
  )
}
