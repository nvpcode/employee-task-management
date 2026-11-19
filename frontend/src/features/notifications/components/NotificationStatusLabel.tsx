import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import type { LogStatus } from '../types'

/** Trạng thái gửi: luôn biểu tượng + chữ + màu. Thành công im lặng (kiểu `quiet`) vì lặp ở gần như mọi dòng; ngoại lệ nổi bật. */
export function NotificationStatusLabel({ status }: { status: LogStatus }) {
  switch (status) {
    case 'sent':
      return (
        <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
          Đã gửi
        </StatusLabel>
      )
    case 'failed':
      return (
        <StatusLabel tone="danger" icon={<AlertCircleIcon className="size-4" />}>
          Thất bại
        </StatusLabel>
      )
    case 'cancelled':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          Đã hủy
        </StatusLabel>
      )
    case 'retrying':
      return (
        <StatusLabel tone="warning" icon={<CircleIcon className="size-4" />}>
          Chờ thử lại
        </StatusLabel>
      )
    case 'sending':
      return (
        <StatusLabel tone="warning" icon={<CircleIcon className="size-4" />}>
          Đang gửi
        </StatusLabel>
      )
    default:
      return (
        <StatusLabel tone="warning" icon={<CircleIcon className="size-4" />}>
          Đang chờ gửi
        </StatusLabel>
      )
  }
}
