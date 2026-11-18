import { CheckCircleIcon, CircleIcon } from '@/components/ui/icons'

import type { PasswordRuleResult } from '../password-rules'

/** Danh sách quy tắc mật khẩu: đạt = biểu tượng tích + màu xanh, chưa đạt = vòng rỗng; có thêm chữ cho trình đọc màn hình. */
export function PasswordRules({ rules }: { rules: PasswordRuleResult[] }) {
  return (
    <ul aria-label="Yêu cầu mật khẩu" className="flex flex-col gap-1.5">
      {rules.map((rule) => (
        <li
          key={rule.id}
          className={`flex items-center gap-2 text-label ${rule.passed ? 'text-success' : 'text-ink-muted'}`}
        >
          {rule.passed ? <CheckCircleIcon className="size-4" /> : <CircleIcon className="size-4" />}
          <span>{rule.label}</span>
          <span className="sr-only">{rule.passed ? 'đã đạt' : 'chưa đạt'}</span>
        </li>
      ))}
    </ul>
  )
}
