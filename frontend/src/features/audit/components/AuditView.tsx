import { useState } from 'react'

import { ChangeLogPanel } from './ChangeLogPanel'
import { LoginLogPanel } from './LoginLogPanel'

type Section = 'changes' | 'logins'

const SECTIONS: ReadonlyArray<{ value: Section; label: string }> = [
  { value: 'changes', label: 'Nhật ký thay đổi' },
  { value: 'logins', label: 'Nhật ký đăng nhập' },
]

/** Màn nhật ký hệ thống cho ADMIN: chuyển giữa nhật ký thay đổi dữ liệu và nhật ký đăng nhập. */
export function AuditView() {
  const [section, setSection] = useState<Section>('changes')

  return (
    <div className="flex flex-col gap-5">
      <div role="group" aria-label="Loại nhật ký" className="flex flex-wrap gap-2">
        {SECTIONS.map((item) => (
          <button
            key={item.value}
            type="button"
            aria-pressed={section === item.value}
            onClick={() => setSection(item.value)}
            className={`inline-flex min-h-11 items-center rounded-md border px-4 text-label font-medium transition-colors md:min-h-10 ${
              section === item.value
                ? 'border-accent bg-accent-soft text-accent-strong'
                : 'border-line bg-surface text-ink hover:bg-canvas'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
      {section === 'changes' ? <ChangeLogPanel /> : <LoginLogPanel />}
    </div>
  )
}
