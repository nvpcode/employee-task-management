import { AlertCircleIcon, CheckCircleIcon, CircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { formatDayMonth } from '@/lib/business-date'

import type { CheckinSummary, StatusSummary } from '../types'
import { DistributionRow } from './DistributionRow'

const ICON = 'size-4'

/** Một câu tóm tắt thay cho dãy thẻ số: đã xác nhận bao nhiêu trên số cần xác nhận, và tỷ lệ đúng giờ. */
function describe(summary: StatusSummary, multiDay: boolean): string {
  const unit = multiDay ? 'lượt' : 'người'
  if (summary.required === 0) return `Không có ${unit} nào cần xác nhận trong khoảng này.`
  const confirmed = summary.on_time + summary.late
  const rate = summary.on_time_rate === null ? '' : ` · đúng giờ ${Math.round(summary.on_time_rate * 100)}%`
  return `Đã xác nhận ${confirmed}/${summary.required} ${unit}${rate}`
}

/** Tỷ lệ đúng giờ của một ngày, "—" khi không ai cần xác nhận (tránh hiển thị 0% sai nghĩa). */
function rateText(summary: StatusSummary): string {
  return summary.on_time_rate === null ? '—' : `${Math.round(summary.on_time_rate * 100)}%`
}

/** Phần tổng hợp check-in: câu tóm tắt, phân bổ theo trạng thái và (khi xem nhiều ngày) từng ngày. */
export function CheckinSection({ data }: { data: CheckinSummary }) {
  const { summary, days } = data
  const multiDay = data.from_date !== data.to_date

  return (
    <section aria-labelledby="dashboard-checkin" className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h2 id="dashboard-checkin" className="text-heading font-semibold text-ink">
          Xác nhận kế hoạch
        </h2>
        <p aria-live="polite" className="text-label font-medium text-ink tabular-nums">
          {describe(summary, multiDay)}
        </p>
        <p className="text-meta text-ink-muted">
          {data.active_employees} nhân viên đang làm việc trong phạm vi
          {multiDay ? ' · mỗi người mỗi ngày tính một lượt, người được miễn trừ không tính vào tỷ lệ' : ''}
        </p>
      </div>

      {summary.total > 0 ? (
        <ul className="flex flex-col">
          <DistributionRow
            tone="success"
            icon={<CheckCircleIcon className={ICON} />}
            label="Đúng giờ"
            count={summary.on_time}
            total={summary.total}
          />
          <DistributionRow
            tone="warning"
            icon={<AlertCircleIcon className={ICON} />}
            label="Trễ"
            count={summary.late}
            total={summary.total}
          />
          {/* Tách "chưa xác nhận" làm hai: phần ĐÃ quá hạn là ngoại lệ (Cảnh Báo, cùng màu "quá hạn" ở mọi màn);
              phần còn hạn là trạng thái bình thường (Trung Tính), nên lúc 08:00 cả nhóm chưa xác nhận không hiện thành báo động. */}
          {data.overdue_not_checked_in > 0 && (
            <DistributionRow
              tone="warning"
              icon={<AlertCircleIcon className={ICON} />}
              label="Chưa xác nhận · quá hạn"
              count={data.overdue_not_checked_in}
              total={summary.total}
            />
          )}
          {summary.not_checked_in - data.overdue_not_checked_in > 0 && (
            <DistributionRow
              tone="quiet"
              icon={<CircleIcon className={ICON} />}
              label="Chưa xác nhận · còn hạn"
              count={summary.not_checked_in - data.overdue_not_checked_in}
              total={summary.total}
            />
          )}
          <DistributionRow
            tone="quiet"
            icon={<MinusCircleIcon className={ICON} />}
            label="Miễn trừ"
            count={summary.exempt}
            total={summary.total}
          />
        </ul>
      ) : (
        <p className="text-label text-ink-muted">Chưa có dữ liệu check-in trong khoảng này.</p>
      )}

      {multiDay && days.length > 0 && (
        <div className="flex flex-col gap-2">
          <h3 className="text-label font-semibold text-ink">Theo ngày</h3>
          <ul className="divide-y divide-line overflow-hidden rounded-lg border border-line bg-surface">
            {[...days].reverse().map(({ business_date: date, summary: day, overdue_not_checked_in: overdue }) => (
              <li key={date} className="flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1 px-4 py-3">
                <p className="font-medium text-ink tabular-nums">{formatDayMonth(date)}</p>
                <p className="text-label text-ink-muted tabular-nums">
                  Cần {day.required} · đúng giờ {day.on_time} · trễ {day.late} · chưa xác nhận {day.not_checked_in}
                  {overdue > 0 ? ` (${overdue} quá hạn)` : ''} ·{' '}
                  <span className="font-medium text-ink">{rateText(day)}</span>
                </p>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  )
}
