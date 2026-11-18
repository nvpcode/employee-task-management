/** Tên cookie và header CSRF; phải khớp backend (`backend/app/features/auth/cookies.py`). */
const CSRF_COOKIE = 'csrf_token'
export const CSRF_HEADER = 'X-CSRF-Token'

/** Đọc mã CSRF từ cookie (cookie này cố ý không HttpOnly); trả null nếu chưa đăng nhập. */
export function readCsrfToken(): string | null {
  const entry = document.cookie.split('; ').find((part) => part.startsWith(`${CSRF_COOKIE}=`))
  return entry ? decodeURIComponent(entry.slice(CSRF_COOKIE.length + 1)) : null
}
