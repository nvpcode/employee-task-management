import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'

import { changePassword, fetchMe, login, logout } from './api'
import type { Me } from './types'

/** Khóa cache của thông tin phiên; mọi nơi cập nhật phiên dùng chung khóa này. */
export const ME_QUERY_KEY = ['auth', 'me'] as const

/** Thông tin phiên hiện tại. Không thử lại khi lỗi vì 401 nghĩa là chưa đăng nhập, thử lại vô ích. */
export function useMe() {
  return useQuery({
    queryKey: ME_QUERY_KEY,
    queryFn: ({ signal }) => fetchMe(signal),
    retry: false,
    staleTime: 60_000,
  })
}

/** Người dùng hiện tại. Chỉ gọi bên trong `RequireAuth` (nơi đã đảm bảo có phiên). */
export function useCurrentUser(): Me {
  const { data } = useMe()
  if (!data) throw new Error('useCurrentUser phải được dùng bên trong RequireAuth.')
  return data
}

export function useLogin() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: login,
    onSuccess: (me) => queryClient.setQueryData(ME_QUERY_KEY, me),
  })
}

export function useLogout() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: logout,
    // Xóa toàn bộ cache để dữ liệu của người dùng cũ không lộ sang người đăng nhập kế tiếp.
    onSuccess: () => queryClient.clear(),
  })
}

/** Đăng xuất rồi về trang đăng nhập (kể cả khi gọi API lỗi, vì cookie phía người dùng không còn cần thiết). */
export function useSignOut() {
  const navigate = useNavigate()
  const logout = useLogout()
  return {
    signOut: () => logout.mutate(undefined, { onSettled: () => navigate('/login', { replace: true }) }),
    isPending: logout.isPending,
  }
}

export function useChangePassword() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: changePassword,
    onSuccess: (me) => queryClient.setQueryData(ME_QUERY_KEY, me),
  })
}
