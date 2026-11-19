import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { fetchCheckinSummary, fetchDepartmentOptions, fetchTaskSummary } from './api'
import type { DashboardFilters } from './types'

const REFRESH_MS = 60_000

/**
 * Tổng hợp check-in. `enabled` tắt truy vấn khi khoảng ngày chưa hợp lệ (tránh gọi API chắc chắn bị từ chối).
 * Tự làm mới mỗi phút để người vừa xác nhận biến khỏi danh sách; giữ dữ liệu cũ khi đổi bộ lọc để màn không nhấp nháy.
 */
export function useCheckinSummary(filters: DashboardFilters, enabled: boolean) {
  return useQuery({
    queryKey: ['dashboard', 'checkin', filters],
    queryFn: ({ signal }) => fetchCheckinSummary(filters, signal),
    enabled,
    placeholderData: keepPreviousData,
    refetchInterval: REFRESH_MS,
  })
}

/** Phân bổ task theo phòng ban đang chọn (rỗng = tất cả trong phạm vi quyền). */
export function useTaskSummary(departmentId: string) {
  return useQuery({
    queryKey: ['dashboard', 'tasks', departmentId],
    queryFn: ({ signal }) => fetchTaskSummary(departmentId, signal),
    placeholderData: keepPreviousData,
    refetchInterval: REFRESH_MS,
  })
}

/** Phòng ban cho ô lọc; chỉ tải khi người dùng có quyền xem danh sách phòng ban (HR/ADMIN). */
export function useDepartmentOptions(enabled: boolean) {
  return useQuery({
    queryKey: ['dashboard', 'department-options'],
    queryFn: ({ signal }) => fetchDepartmentOptions(signal),
    enabled,
    staleTime: 5 * 60_000,
  })
}
