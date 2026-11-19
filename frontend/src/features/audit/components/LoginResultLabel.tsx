import { AlertCircleIcon, CheckCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { loginReasonLabel } from '../labels'
import type { LoginLog } from '../types'

/**
 * Kết quả một lần đăng nhập. Thành công là trạng thái bình thường nên im lặng; thất bại dùng tông cảnh báo
 * (không đỏ gắt vì dò sai mật khẩu là chuyện thường gặp), kèm biểu tượng và chữ để màu không là kênh duy nhất.
 */
export function LoginResultLabel({ log }: { log: Pick<LoginLog, 'success' | 'reason'> }) {
  if (log.success) {
    return (
      <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
        Thành công
      </StatusLabel>
    )
  }
  return (
    <div className="flex flex-col items-start gap-1">
      <StatusLabel tone="warning" icon={<AlertCircleIcon className="size-4" />}>
        Thất bại
      </StatusLabel>
      <span className="text-meta text-ink-muted">{loginReasonLabel(log.reason)}</span>
    </div>
  )
}
