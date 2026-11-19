import { ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'

import { useRules } from '../hooks'
import { RuleRow } from './RuleRow'

/** Khu vực "Quy tắc nhắc" của ADMIN: bật/tắt và đổi giờ từng quy tắc. Mã, mức và người nhận của quy tắc không đổi được. */
export function RulesPanel() {
  const { data, error, isPending, refetch } = useRules()

  return (
    <section aria-labelledby="notification-rules" className="rounded-lg border border-line bg-surface">
      <div className="border-b border-line px-4 py-3 md:px-5">
        <h2 id="notification-rules" className="text-heading font-semibold text-ink">
          Quy tắc nhắc
        </h2>
        <p className="mt-1 max-w-prose text-label text-ink-muted">
          Giờ nhắc tính theo múi giờ lịch làm việc của từng nhân viên. Thay đổi có hiệu lực trong vòng một phút và được
          ghi vào nhật ký thao tác.
        </p>
      </div>
      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : (
        <ul className="divide-y divide-line-soft">
          {(data ?? []).map((rule) => (
            <RuleRow key={rule.code} rule={rule} />
          ))}
        </ul>
      )}
    </section>
  )
}
