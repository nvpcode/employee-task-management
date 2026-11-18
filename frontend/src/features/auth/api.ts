import { apiRequest } from '@/lib/api/client'

import type { ChangePasswordPayload, LoginPayload, Me } from './types'

/** Đăng nhập; thành công thì backend đặt cookie phiên và trả thông tin người dùng. */
export function login(payload: LoginPayload): Promise<Me> {
  return apiRequest<Me>('/auth/login', { method: 'POST', body: payload })
}

export function logout(): Promise<void> {
  return apiRequest<void>('/auth/logout', { method: 'POST' })
}

/** Lấy thông tin phiên hiện tại; ném `ApiError` 401 nếu chưa đăng nhập. */
export function fetchMe(signal?: AbortSignal): Promise<Me> {
  return apiRequest<Me>('/auth/me', { signal })
}

export function changePassword(payload: ChangePasswordPayload): Promise<Me> {
  return apiRequest<Me>('/auth/change-password', { method: 'POST', body: payload })
}
