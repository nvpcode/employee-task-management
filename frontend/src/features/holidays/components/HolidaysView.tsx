import { useState } from 'react'

import { SelectField } from '@/components/ui/SelectField'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'
import { todayInBusinessTz } from '@/lib/business-date'

import { useHolidays } from '../hooks'
import { HolidayForm } from './HolidayForm'
import { HolidayRow } from './HolidayRow'

/** Năm chọn được: năm trước, năm nay và hai năm tới (HR thường nhập trước ngày lễ năm sau). */
function yearOptions(current: number): number[] {
  return [current - 1, current, current + 1, current + 2]
}

/** Mục "Ngày lễ công ty": chọn năm, xem, thêm và xóa ngày lễ. */
export function HolidaysView() {
  const currentYear = Number(todayInBusinessTz().slice(0, 4))
  const [year, setYear] = useState(currentYear)
  const { data, error, isPending, refetch } = useHolidays(year)

  return (
    <section aria-labelledby="holidays-title" className="rounded-lg border border-line bg-surface">
      <div className="flex flex-wrap items-end justify-between gap-3 border-b border-line px-4 py-3 md:px-5">
        <div>
          <h2 id="holidays-title" className="text-heading font-semibold text-ink">
            Ngày lễ công ty
          </h2>
          <p className="max-w-prose text-meta text-ink-muted">
            Hãy tự rà soát theo thông báo nghỉ lễ chính thức mỗi năm: Tết và ngày nghỉ bù thay đổi theo năm, hệ thống
            không có dữ liệu mẫu nào đáng tin hơn bạn. Ngày lễ không phải check-in và không bị trừ vào ngày nghỉ phép.
          </p>
        </div>
        <div className="w-32">
          <SelectField label="Năm" value={year} onChange={(event) => setYear(Number(event.target.value))}>
            {yearOptions(currentYear).map((option) => (
              <option key={option} value={option}>
                {option}
              </option>
            ))}
          </SelectField>
        </div>
      </div>

      <HolidayForm year={year} />

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : data.items.length === 0 ? (
        <div className="p-4 md:p-5">
          <EmptyState message={`Năm ${year} chưa có ngày lễ nào. Hãy thêm các ngày nghỉ lễ chính thức của công ty.`} />
        </div>
      ) : (
        <ul className="divide-y divide-line-soft">
          {data.items.map((holiday) => (
            <HolidayRow key={holiday.id} holiday={holiday} />
          ))}
        </ul>
      )}
    </section>
  )
}
