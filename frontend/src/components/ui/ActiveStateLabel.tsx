import { CheckCircleIcon, MinusCircleIcon } from './icons'
import { StatusLabel } from './StatusLabel'

interface ActiveStateLabelProps {
  active: boolean
  activeText: string
  inactiveText: string
}

/**
 * Nhãn "đang hoạt động / đã ngừng" dùng cho nhân viên và phòng ban. Trạng thái bình thường (đang hoạt động) để
 * dạng nhẹ; trạng thái ngoại lệ (đã ngừng) mới nổi bật, vì ngoại lệ mới là tín hiệu cần quét thấy.
 */
export function ActiveStateLabel({ active, activeText, inactiveText }: ActiveStateLabelProps) {
  return active ? (
    <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
      {activeText}
    </StatusLabel>
  ) : (
    <StatusLabel tone="quiet" icon={<MinusCircleIcon className="size-4" />}>
      {inactiveText}
    </StatusLabel>
  )
}
