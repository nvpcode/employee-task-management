import { ChevronDownIcon } from '@/components/ui/icons'

interface ExpandButtonProps {
  expanded: boolean
  onToggle: () => void
  /** Mô tả dòng này cho trình đọc màn hình, ví dụ "Cập nhật nhân viên lúc 10:30". */
  describe: string
}

/** Nút mở/đóng chi tiết thay đổi của một dòng; vùng chạm 44px trên điện thoại. */
export function ExpandButton({ expanded, onToggle, describe }: ExpandButtonProps) {
  return (
    <button
      type="button"
      aria-expanded={expanded}
      aria-label={`${expanded ? 'Ẩn' : 'Xem'} chi tiết: ${describe}`}
      onClick={onToggle}
      className="inline-flex min-h-11 items-center gap-1.5 rounded-md px-2 text-meta font-medium text-accent hover:bg-accent-soft md:min-h-9"
    >
      {expanded ? 'Ẩn chi tiết' : 'Chi tiết'}
      <ChevronDownIcon className={`size-4 transition-transform ${expanded ? 'rotate-180' : ''}`} />
    </button>
  )
}
