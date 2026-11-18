import { apiRequest } from '@/lib/api/client'
import type { Page } from '@/types/api'

import type { DayPart, Leave, LeaveInput, LeavePreview, LeaveStatus } from './types'

/** Danh sách đơn trong phạm vi quyền (nhân viên: của mình; quản lý: mình + nhóm; HR/ADMIN: tất cả). */
export function fetchLeaves(
  filters: { status?: LeaveStatus; employeeId?: string },
  signal?: AbortSignal,
): Promise<Page<Leave>> {
  return apiRequest<Page<Leave>>('/leaves', {
    query: { status: filters.status, employee_id: filters.employeeId, page: 1, limit: 50 },
    signal,
  })
}

export function createLeave(input: LeaveInput): Promise<Leave> {
  return apiRequest<Leave>('/leaves', { method: 'POST', body: input })
}

/** Số ngày làm việc thực sự bị trừ của một khoảng nghỉ, theo lịch của chính người dùng và ngày lễ công ty. */
export function fetchLeavePreview(
  range: { from: string; to: string; dayPart: DayPart },
  signal?: AbortSignal,
): Promise<LeavePreview> {
  return apiRequest<LeavePreview>('/leaves/preview', {
    query: { from_date: range.from, to_date: range.to, day_part: range.dayPart },
    signal,
  })
}

/** Duyệt/từ chối/hủy một đơn; `note` là lý do (bắt buộc khi từ chối, và khi HR hủy đơn đã bắt đầu). Quyền thật do backend kiểm tra. */
export function decideLeave(leaveId: string, action: 'approve' | 'reject' | 'cancel', note?: string): Promise<Leave> {
  return apiRequest<Leave>(`/leaves/${leaveId}/${action}`, {
    method: 'POST',
    body: note ? { note } : undefined,
  })
}
