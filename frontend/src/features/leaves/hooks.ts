import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { createLeave, decideLeave, fetchLeavePreview, fetchLeaves } from './api'
import type { DayPart, LeaveStatus } from './types'

/** Danh sách đơn theo bộ lọc; tự tải lại khi quay lại tab để người duyệt thấy đơn mới. */
export function useLeaves(filters: { status?: LeaveStatus; employeeId?: string }) {
  return useQuery({
    queryKey: ['leaves', filters],
    queryFn: ({ signal }) => fetchLeaves(filters, signal),
    placeholderData: keepPreviousData,
  })
}

/** Xem trước số ngày làm việc; chỉ gọi khi đã chọn đủ ngày và khoảng hợp lệ. */
export function useLeavePreview(from: string, to: string, dayPart: DayPart) {
  const valid = from !== '' && to !== '' && to >= from
  return useQuery({
    queryKey: ['leave-preview', from, to, dayPart],
    queryFn: ({ signal }) => fetchLeavePreview({ from, to, dayPart }, signal),
    enabled: valid,
  })
}

/** Đơn nghỉ đổi thì trạng thái check-in cũng đổi (miễn trừ), nên làm mới cả `leaves` lẫn `checkins`. */
function useRefreshAfterLeaveChange() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: ['leaves'] }),
      queryClient.invalidateQueries({ queryKey: ['checkins'] }),
    ])
}

export function useCreateLeave() {
  const refresh = useRefreshAfterLeaveChange()
  return useMutation({ mutationFn: createLeave, onSuccess: refresh })
}

export function useDecideLeave() {
  const refresh = useRefreshAfterLeaveChange()
  return useMutation({
    mutationFn: ({
      leaveId,
      action,
      note,
    }: {
      leaveId: string
      action: 'approve' | 'reject' | 'cancel'
      note?: string
    }) => decideLeave(leaveId, action, note),
    onSuccess: refresh,
  })
}
