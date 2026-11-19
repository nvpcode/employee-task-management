import { apiRequest } from '@/lib/api/client'
import type { Page } from '@/types/api'

import type { Holiday, HolidayInput } from './types'

/** Ngày lễ của một năm, xếp theo ngày tăng dần. Một năm không thể quá 100 ngày lễ nên một trang là đủ. */
export function fetchHolidays(year: number, signal?: AbortSignal): Promise<Page<Holiday>> {
  return apiRequest<Page<Holiday>>('/holidays', { query: { year, page: 1, limit: 100 }, signal })
}

export function createHoliday(input: HolidayInput): Promise<Holiday> {
  return apiRequest<Holiday>('/holidays', { method: 'POST', body: input })
}

export function deleteHoliday(id: string): Promise<void> {
  return apiRequest<void>(`/holidays/${id}`, { method: 'DELETE' })
}
