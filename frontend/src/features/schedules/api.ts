import { apiRequest } from '@/lib/api/client'
import type { Page } from '@/types/api'

import type { Schedule, ScheduleCreateInput, ScheduleUpdateInput } from './types'

/** Toàn bộ lịch (backend giới hạn 100 bản ghi/trang, đủ cho số lịch của một công ty); lịch mặc định đứng đầu. */
export function fetchSchedules(signal?: AbortSignal): Promise<Page<Schedule>> {
  return apiRequest<Page<Schedule>>('/work-schedules', { query: { page: 1, limit: 100 }, signal })
}

export function createSchedule(input: ScheduleCreateInput): Promise<Schedule> {
  return apiRequest<Schedule>('/work-schedules', { method: 'POST', body: input })
}

export function updateSchedule(id: string, input: ScheduleUpdateInput): Promise<Schedule> {
  return apiRequest<Schedule>(`/work-schedules/${id}`, { method: 'PATCH', body: input })
}
