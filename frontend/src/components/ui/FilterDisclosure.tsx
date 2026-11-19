import { useId, useState, type ReactNode } from 'react'

import { Button } from '@/components/ui/Button'
import { ChevronDownIcon } from '@/components/ui/icons'

interface FilterDisclosureProps {
  /** Số bộ lọc đang khác mặc định nằm trong vùng thu gọn, hiện trên nút để biết danh sách đang bị lọc dù vùng đóng. */
  activeCount: number
  /** Một dòng ngắn cạnh nút trên điện thoại (ví dụ khoảng ngày đang xem), để vùng đóng vẫn không giấu ngữ cảnh. */
  summary?: ReactNode
  /** Buộc vùng lọc mở (ví dụ khoảng ngày đang lỗi), để lỗi hiện tại ô không bị giấu sau nút đã đóng. */
  forceOpen?: boolean
  /**
   * Đặt lại bộ lọc về mặc định của màn. Nơi dùng chỉ truyền khi bộ lọc đang khác mặc định; nút nằm NGOÀI vùng thu gọn
   * để trên điện thoại vẫn thấy và bấm được mà không phải mở vùng lọc.
   */
  onReset?: () => void
  children: ReactNode
}

/**
 * Thu gọn cụm bộ lọc trên điện thoại: dưới `md` chỉ còn nút "Bộ lọc (n)" mở/đóng vùng lọc, để dữ liệu không bị đẩy
 * xuống dưới cả màn hình ô nhập. Từ `md` vùng lọc luôn hiện và nút ẩn đi, giữ nguyên bố cục máy tính.
 *
 * Dùng chung cho Tổng quan và Công việc (trước đây mỗi feature giữ một bản riêng, dễ lệch hành vi).
 */
export function FilterDisclosure({ activeCount, summary, forceOpen = false, onReset, children }: FilterDisclosureProps) {
  const [userOpen, setOpen] = useState(false)
  const open = userOpen || forceOpen
  const panelId = useId()

  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1 md:hidden">
        <Button variant="secondary" aria-expanded={open} aria-controls={panelId} onClick={() => setOpen(!userOpen)} disabled={forceOpen} className="gap-2">
          {activeCount > 0 ? `Bộ lọc (${activeCount})` : 'Bộ lọc'}
          <ChevronDownIcon className={`size-4 transition-transform ${open ? 'rotate-180' : ''}`} />
        </Button>
        {summary && <p className="text-meta text-ink-muted tabular-nums">{summary}</p>}
      </div>
      <div id={panelId} className={open ? 'block' : 'hidden md:block'}>
        {children}
      </div>
      {onReset && (
        <div>
          <button
            type="button"
            onClick={onReset}
            className="inline-flex min-h-11 items-center rounded-md px-2 text-label font-medium text-accent-strong underline underline-offset-2 hover:bg-accent-soft md:min-h-10"
          >
            Về mặc định
          </button>
        </div>
      )}
    </div>
  )
}
