import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { createSchedule, fetchSchedules, updateSchedule } from './api'
import type { ScheduleUpdateInput } from './types'

const SCHEDULES_KEY = ['work-schedules'] as const

export function useSchedules() {
  return useQuery({ queryKey: SCHEDULES_KEY, queryFn: ({ signal }) => fetchSchedules(signal) })
}

/**
 * Lịch đổi thì hạn/ngày làm việc hiệu lực của nhân viên đổi theo, nên làm mới cả trạng thái check-in.
 * Đổi mặc định ảnh hưởng nhiều dòng khác (cờ mặc định cũ bị bỏ) nên luôn tải lại cả danh sách.
 */
function useRefreshAfterScheduleChange() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: SCHEDULES_KEY }),
      queryClient.invalidateQueries({ queryKey: ['checkins'] }),
    ])
}

export function useCreateSchedule() {
  const refresh = useRefreshAfterScheduleChange()
  return useMutation({ mutationFn: createSchedule, onSuccess: refresh })
}

export function useUpdateSchedule() {
  const refresh = useRefreshAfterScheduleChange()
  return useMutation({
    mutationFn: ({ id, input }: { id: string; input: ScheduleUpdateInput }) => updateSchedule(id, input),
    onSuccess: refresh,
  })
}
