import type { ReactNode } from 'react'

import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'

import type { TaskStatus } from '../types'
import type { Tone } from './DistributionRow'

const ICON = 'size-4'

/** Vòng tròn đầy một nửa: "đang làm", khác với vòng rỗng của "chưa làm" ngay cả khi in đen trắng. */
function HalfCircleIcon() {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.75}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
      className={`shrink-0 ${ICON}`}
    >
      <circle cx="12" cy="12" r="9" />
      <path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor" />
    </svg>
  )
}

interface TaskStatusMeta {
  label: string
  tone: Tone
  icon: ReactNode
}

/** Nhãn, màu và biểu tượng của từng trạng thái task; thứ tự khóa theo vòng đời công việc. */
export const TASK_STATUS_META: Record<TaskStatus, TaskStatusMeta> = {
  todo: { label: 'Chưa làm', tone: 'quiet', icon: <CircleIcon className={ICON} /> },
  in_progress: { label: 'Đang làm', tone: 'quiet', icon: <HalfCircleIcon /> },
  blocked: { label: 'Đang vướng', tone: 'warning', icon: <AlertCircleIcon className={ICON} /> },
  done: { label: 'Hoàn thành', tone: 'success', icon: <CheckCircleIcon className={ICON} /> },
  cancelled: { label: 'Đã hủy', tone: 'quiet', icon: <MinusCircleIcon className={ICON} /> },
}

export const TASK_STATUS_ORDER: readonly TaskStatus[] = ['todo', 'in_progress', 'blocked', 'done', 'cancelled']
