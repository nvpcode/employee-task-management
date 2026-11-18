/**
 * Quy tắc mật khẩu hiển thị trực tiếp khi người dùng gõ. Chỉ để HƯỚNG DẪN: backend mới là nơi quyết định
 * (xem `backend/app/core/password_policy.py`, kể cả việc từ chối mật khẩu quá phổ biến mà client không biết).
 */

/** Số ký tự tối thiểu; phải khớp `MIN_PASSWORD_LENGTH` ở backend. */
export const MIN_PASSWORD_LENGTH = 10

export interface PasswordRuleResult {
  id: 'length' | 'letters-digits' | 'match'
  label: string
  passed: boolean
}

/** Đánh giá từng quy tắc cho mật khẩu mới và ô nhập lại. */
export function evaluatePasswordRules(password: string, confirm: string): PasswordRuleResult[] {
  return [
    {
      id: 'length',
      label: `Ít nhất ${MIN_PASSWORD_LENGTH} ký tự`,
      passed: password.length >= MIN_PASSWORD_LENGTH,
    },
    {
      id: 'letters-digits',
      label: 'Có cả chữ và số',
      passed: /\p{L}/u.test(password) && /\p{N}/u.test(password),
    },
    {
      id: 'match',
      label: 'Hai ô mật khẩu mới khớp nhau',
      passed: password.length > 0 && password === confirm,
    },
  ]
}

export function allRulesPassed(rules: PasswordRuleResult[]): boolean {
  return rules.every((rule) => rule.passed)
}
