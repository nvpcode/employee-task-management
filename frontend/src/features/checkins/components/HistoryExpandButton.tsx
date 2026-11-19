import { ChevronDownIcon } from '@/components/ui/icons'

interface HistoryExpandButtonProps {
  expanded: boolean
  onToggle: () => void
  /** Mô tả dòng cho trình đọc màn hình, ví dụ "Thứ Tư, 18/11/2026". */
  describe: string
}

/** Nút mở/đóng danh sách việc lúc xác nhận của một dòng; vùng chạm 44px trên điện thoại. */
export function HistoryExpandButton({ expanded, onToggle, describe }: HistoryExpandButtonProps) {
  return (
    <button
      type="button"
      aria-expanded={expanded}
      aria-label={`${expanded ? 'Ẩn' : 'Xem'} danh sách việc lúc xác nhận: ${describe}`}
      onClick={onToggle}
      className="inline-flex min-h-11 items-center gap-1.5 rounded-md px-2 text-meta font-medium text-accent hover:bg-accent-soft md:min-h-9"
    >
      {expanded ? 'Ẩn danh sách việc' : 'Xem danh sách việc'}
      <ChevronDownIcon className={`size-4 transition-transform ${expanded ? 'rotate-180' : ''}`} />
    </button>
  )
}
