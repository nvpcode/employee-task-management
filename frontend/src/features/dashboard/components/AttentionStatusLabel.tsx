import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import type { CheckinRow } from '../types'

/**
 * Nhãn trạng thái trong danh sách cần chú ý. Ngoại lệ (trễ, chưa xác nhận đã quá hạn) có nền màu để quét ra ngay;
 * trạng thái còn lại im lặng. Luôn có biểu tượng + chữ, màu không là kênh duy nhất.
 */
export function AttentionStatusLabel({ row }: { row: Pick<CheckinRow, 'status' | 'is_overdue'> }) {
  switch (row.status) {
    case 'late':
      return (
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          Trễ
        </StatusLabel>
      )
    case 'on_time':
      return (
        <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
          Đúng giờ
        </StatusLabel>
      )
    case 'exempt':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          Miễn trừ
        </StatusLabel>
      )
    default:
      return row.is_overdue ? (
        <StatusLabel tone="danger" icon={<AlertCircleIcon className="size-4" />}>
          Chưa xác nhận · quá hạn
        </StatusLabel>
      ) : (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<CircleIcon className="size-4" />}>
          Chưa xác nhận
        </StatusLabel>
      )
  }
}
