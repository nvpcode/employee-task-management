import { useEffect, useState } from 'react'
import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import { confirmCheckin, fetchHistory, fetchTeamStatus, fetchToday } from './api'
import type { HistoryFilters, TeamFilters } from './types'

export const TODAY_QUERY_KEY = ['checkins', 'today'] as const

/** Trạng thái hôm nay. Tự tải lại khi quay lại tab để không hiển thị trạng thái cũ sau khi để máy ngủ qua đêm. */
export function useToday() {
  return useQuery({
    queryKey: TODAY_QUERY_KEY,
    queryFn: ({ signal }) => fetchToday(signal),
    refetchOnWindowFocus: true,
  })
}

/** Xác nhận kế hoạch hôm nay rồi tải lại trạng thái. Gọi lại khi đã xác nhận không đổi giờ (backend idempotent). */
export function useConfirmCheckin() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (note: string | null) => confirmCheckin(note),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: TODAY_QUERY_KEY }),
  })
}

/**
 * Số phút còn lại tới hạn, tính theo giờ MÁY CHỦ: lấy độ lệch giữa đồng hồ máy chủ và đồng hồ trình duyệt lúc nhận dữ liệu
 * rồi cộng vào giờ hiện tại của trình duyệt. Nhờ vậy đồng hồ máy người dùng sai vẫn hiển thị đúng; nhưng việc
 * đúng giờ/trễ luôn do máy chủ quyết định khi xác nhận. Cập nhật mỗi 30 giây (không đếm giây, để không gây áp lực).
 */
export function useMinutesToDeadline(serverNow: string, deadlineAt: string, receivedAt: number): number {
  const offset = Date.parse(serverNow) - receivedAt
  const compute = () => Math.ceil((Date.parse(deadlineAt) - (Date.now() + offset)) / 60000)
  const [minutes, setMinutes] = useState(compute)

  useEffect(() => {
    setMinutes(compute())
    const timer = window.setInterval(() => setMinutes(compute()), 30_000)
    return () => window.clearInterval(timer)
  }, [serverNow, deadlineAt, receivedAt])

  return minutes
}

/**
 * Trạng thái cả nhóm theo ngày. Tự làm mới mỗi phút để quản lý thấy người vừa xác nhận mà không cần tải lại trang;
 * giữ dữ liệu cũ trong lúc tải để bảng không nhấp nháy khi đổi bộ lọc.
 */
export function useTeamStatus(filters: TeamFilters, page: PageParams) {
  return useQuery({
    queryKey: ['checkins', 'team', filters, page],
    queryFn: ({ signal }) => fetchTeamStatus(filters, page, signal),
    placeholderData: keepPreviousData,
    refetchInterval: 60_000,
  })
}

/**
 * Lịch sử xác nhận theo bộ lọc. `enabled` = false khi khoảng ngày chưa hợp lệ để không gọi API với tham số sai.
 * Giữ dữ liệu cũ trong lúc tải để danh sách không nhấp nháy khi đổi trang/bộ lọc; không tự làm mới vì lịch sử ít đổi.
 */
export function useCheckinHistory(filters: HistoryFilters, page: PageParams, enabled: boolean) {
  return useQuery({
    queryKey: ['checkins', 'history', filters, page],
    queryFn: ({ signal }) => fetchHistory(filters, page, signal),
    placeholderData: keepPreviousData,
    enabled,
  })
}
