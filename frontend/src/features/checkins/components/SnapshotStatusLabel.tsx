import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { taskStatusText } from '../history-labels'

/**
 * Nhãn trạng thái task trong snapshot. Cùng quy ước với màn Công việc: chỉ "đang vướng" nổi bật, còn lại im lặng.
 * Viết lại tại đây vì feature tasks không mở nhãn của nó qua `index.ts`.
 */
export function SnapshotStatusLabel({ status }: { status: string }) {
  const text = taskStatusText(status)
  switch (status) {
    case 'blocked':
      return (
        <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'done':
      return (
        <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    case 'cancelled':
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
    default:
      return (
        <StatusLabel tone="quiet" emphasis="quiet" icon={<CircleIcon className="size-4" />}>
          {text}
        </StatusLabel>
      )
  }
}
