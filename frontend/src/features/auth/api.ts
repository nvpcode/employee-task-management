import { apiRequest } from '@/lib/api/client'

import type {
  ChangePasswordPayload,
  ForgotPasswordPayload,
  LoginPayload,
  Me,
  ResetPasswordPayload,
  VerifyResetTokenResult,
} from './types'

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

/** Yêu cầu gửi liên kết đặt lại mật khẩu. Backend luôn trả 202 với thông điệp chung (không lộ email có tồn tại). */
export function forgotPassword(payload: ForgotPasswordPayload): Promise<{ message: string }> {
  return apiRequest<{ message: string }>('/auth/forgot-password', { method: 'POST', body: payload })
}

/** Kiểm tra liên kết đặt lại khi mở trang (chỉ đọc, không tiêu thụ token). Luôn trả 200 với `valid` true/false. */
export function verifyResetToken(token: string, signal?: AbortSignal): Promise<VerifyResetTokenResult> {
  return apiRequest<VerifyResetTokenResult>('/auth/reset-password/verify', {
    method: 'POST',
    body: { token },
    signal,
  })
}

/** Đặt mật khẩu mới bằng token trong email; thành công trả 204 và KHÔNG đăng nhập hộ. */
export function resetPassword(payload: ResetPasswordPayload): Promise<void> {
  return apiRequest<void>('/auth/reset-password', { method: 'POST', body: payload })
}
