import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import type { LeaveStatus } from '../types'

/** Trạng thái đơn nghỉ: luôn biểu tượng + chữ + màu. Từ chối dùng màu nguy hiểm nhưng chữ điềm đạm. */
export function LeaveStatusLabel({ status }: { status: LeaveStatus }) {
  switch (status) {
    case 'approved':
      return (
        <StatusLabel tone="success" icon={<CheckCircleIcon className="size-4" />}>
          Đã duyệt
        </StatusLabel>
      )
    case 'rejected':
      return (
        <StatusLabel tone="danger" icon={<AlertCircleIcon className="size-4" />}>
          Bị từ chối
        </StatusLabel>
      )
    case 'cancelled':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          Đã hủy
        </StatusLabel>
      )
    default:
      return (
        <StatusLabel tone="quiet" icon={<CircleIcon className="size-4" />}>
          Chờ duyệt
        </StatusLabel>
      )
  }
}
