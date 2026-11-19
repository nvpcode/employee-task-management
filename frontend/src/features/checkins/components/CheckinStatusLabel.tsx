import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { StatusLabel } from '@/components/ui/StatusLabel'

import { EXEMPT_REASON_LABEL } from '../deadline-text'
import type { CheckinStatus, ExemptReason } from '../types'

/**
 * Dữ liệu tối thiểu để vẽ nhãn. Khai báo theo hình dạng thay vì `Pick<TeamStatusItem, ...>` để màn Tổng quan
 * (dòng `CheckinRow` của feature dashboard, cùng trường) dùng chung được mà không phải phụ thuộc kiểu nội bộ.
 */
export interface CheckinStatusLabelItem {
  status: CheckinStatus
  exempt_reason: ExemptReason | null
  /** Chưa xác nhận và đã quá hạn theo máy chủ. */
  is_overdue: boolean
}

/**
 * Nguồn nhãn trạng thái check-in duy nhất cho mọi màn (Nhóm hôm nay, Tổng quan), để cùng một trạng thái luôn cùng
 * chữ, biểu tượng và màu. Trạng thái bình thường (đúng giờ, chưa xác nhận còn hạn, miễn trừ) im lặng; ngoại lệ
 * (trễ, chưa xác nhận đã quá hạn) dùng Cảnh Báo có nền để quét ra ngay. Không dùng Nguy Hiểm: theo DESIGN.md màu đó
 * dành cho lỗi thật, còn quá hạn chỉ là việc cần nhắc.
 */
export function CheckinStatusLabel({ item }: { item: CheckinStatusLabelItem }) {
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
