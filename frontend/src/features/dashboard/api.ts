import { apiRequest } from '@/lib/api/client'

import type { CheckinSummary, DashboardFilters, DepartmentOptions, TaskSummary } from './types'

/** Tổng hợp check-in theo khoảng ngày; phạm vi (nhóm của quản lý hay toàn công ty) do backend quyết định theo vai trò. */
export function fetchCheckinSummary(filters: DashboardFilters, signal?: AbortSignal): Promise<CheckinSummary> {
  return apiRequest<CheckinSummary>('/reports/checkin-summary', {
    query: {
      from_date: filters.from,
      to_date: filters.to,
      department_id: filters.departmentId,
      status: filters.status,
    },
    signal,
  })
}

/** Phân bổ task theo trạng thái, phòng ban và người phụ trách. Task phản ánh tình hình hiện tại nên không lọc theo ngày. */
export function fetchTaskSummary(departmentId: string, signal?: AbortSignal): Promise<TaskSummary> {
  return apiRequest<TaskSummary>('/reports/task-summary', {
    query: { department_id: departmentId },
    signal,
  })
}

/** Danh sách phòng ban cho ô lọc (API này chỉ HR/ADMIN gọi được; trần 100 phòng ban mỗi trang). */
export function fetchDepartmentOptions(signal?: AbortSignal): Promise<DepartmentOptions> {
  return apiRequest<DepartmentOptions>('/departments', { query: { page: 1, limit: 100 }, signal })
}
