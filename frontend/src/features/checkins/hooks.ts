import { useEffect, useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { confirmCheckin, fetchToday } from './api'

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
