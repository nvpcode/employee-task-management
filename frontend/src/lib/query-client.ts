import { QueryClient } from '@tanstack/react-query'

import { ApiError } from '@/lib/api/errors'

/** Số lần thử lại tối đa cho lỗi mạng/máy chủ tạm thời. */
const MAX_RETRIES = 1

/** QueryClient dùng chung toàn app. Không thử lại với lỗi 4xx vì thử lại cũng cho kết quả như cũ. */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 30_000, // 30 giây: tránh gọi lại API liên tục khi chuyển trang qua lại
      refetchOnWindowFocus: false,
      retry: (failureCount, error) => {
        if (error instanceof ApiError && error.status >= 400 && error.status < 500) return false
        return failureCount < MAX_RETRIES
      },
    },
  },
})
