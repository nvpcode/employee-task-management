/**
 * Mật khẩu tạm cho nhân viên mới. Tạo bằng bộ sinh số ngẫu nhiên của trình duyệt (`crypto`), không dùng `Math.random`.
 */

/** Phải khớp `MIN_PASSWORD_LENGTH` ở `backend/app/core/password_policy.py`. */
const MIN_LENGTH = 10
const GENERATED_LENGTH = 14

// Bỏ các ký tự dễ nhầm khi đọc/chép tay (0 O, 1 l I) vì mật khẩu thường được chuyển qua tin nhắn hoặc đọc miệng.
const LETTERS = 'ABCDEFGHJKMNPQRSTUVWXYZabcdefghjkmnpqrstuvwxyz'
const DIGITS = '23456789'
const ALPHABET = LETTERS + DIGITS

/** Chọn một ký tự ngẫu nhiên, loại phần dư để mọi ký tự có xác suất như nhau. */
function pick(source: string): string {
  const limit = 256 - (256 % source.length)
  const buffer = new Uint8Array(1)
  do {
    crypto.getRandomValues(buffer)
  } while (buffer[0] >= limit)
  return source[buffer[0] % source.length]
}

/** Sinh mật khẩu tạm đạt chính sách: đủ dài, có cả chữ và số. */
export function generateTempPassword(): string {
  let password = ''
  do {
    password = Array.from({ length: GENERATED_LENGTH }, () => pick(ALPHABET)).join('')
  } while (!/[A-Za-z]/.test(password) || !/[0-9]/.test(password))
  return password
}

/**
 * Lý do mật khẩu chưa đạt (để báo ngay khi gõ) hoặc null. Chỉ là gợi ý phía client: backend còn từ chối mật khẩu
 * quá phổ biến mà client không biết.
 */
export function findPasswordProblem(password: string): string | null {
  if (password.length < MIN_LENGTH) return `Mật khẩu cần ít nhất ${MIN_LENGTH} ký tự.`
  if (!/\p{L}/u.test(password) || !/\p{N}/u.test(password)) return 'Mật khẩu cần có cả chữ và số.'
  return null
}
