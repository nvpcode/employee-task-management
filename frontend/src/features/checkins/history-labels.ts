import type { CheckinRecord } from './types'

/** Nhãn trạng thái task trong snapshot. Backend trả chuỗi thô nên tra bảng và rơi về chính chuỗi nếu gặp giá trị lạ. */
const TASK_STATUS_TEXT: Record<string, string> = {
  todo: 'Chưa làm',
  in_progress: 'Đang làm',
  blocked: 'Đang vướng',
  done: 'Hoàn thành',
  cancelled: 'Đã hủy',
}

const TASK_PRIORITY_TEXT: Record<string, string> = {
  low: 'Thấp',
  medium: 'Trung bình',
  high: 'Cao',
  urgent: 'Khẩn',
}

export function taskStatusText(status: string): string {
  return TASK_STATUS_TEXT[status] ?? status
}

export function taskPriorityText(priority: string): string {
  return TASK_PRIORITY_TEXT[priority] ?? priority
}

/**
 * Một câu tóm tắt thay cho dãy thẻ số. Backend chỉ trả tổng số bản ghi, không trả số lần trễ cả khoảng, nên số "trễ"
 * đếm trên các dòng đang tải: chính xác khi mọi kết quả nằm gọn trong một trang, còn nhiều trang thì nói rõ là "trong trang này".
 */
export function summarizeHistory(items: CheckinRecord[], total: number): string {
  const late = items.filter((item) => item.status === 'late').length
  if (items.length >= total) return `${total} lần xác nhận, ${late} lần trễ`
  return `${total} lần xác nhận; trang này có ${late} lần trễ`
}
