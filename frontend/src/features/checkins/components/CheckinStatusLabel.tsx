import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { EXEMPT_REASON_LABEL } from '../deadline-text'
import type { TeamStatusItem } from '../types'

/**
 * Nhãn trạng thái của một người trong danh sách nhóm. Trạng thái bình thường (đúng giờ, chưa xác nhận còn hạn,
 * miễn trừ) im lặng; ngoại lệ (trễ, chưa xác nhận đã quá hạn) mới có nền màu để quản lý quét ra ngay.
 */
export function CheckinStatusLabel({ item }: { item: Pick<TeamStatusItem, 'status' | 'is_overdue' | 'exempt_reason'> }) {
  switch (item.status) {
    case 'on_time':
      return (
        <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
          Đúng giờ
        </StatusLabel>
      )
    case 'late':
      return (
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          Trễ
        </StatusLabel>
      )
    case 'exempt':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          Miễn trừ{item.exempt_reason ? ` · ${EXEMPT_REASON_LABEL[item.exempt_reason]}` : ''}
        </StatusLabel>
      )
    default:
      return item.is_overdue ? (
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          Chưa xác nhận · quá hạn
        </StatusLabel>
      ) : (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<CircleIcon className="size-4" />}>
          Chưa xác nhận
        </StatusLabel>
      )
  }
}
