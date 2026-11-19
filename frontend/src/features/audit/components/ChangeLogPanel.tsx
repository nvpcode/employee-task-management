import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { DateRangeFilter, describeDateRange, lastDaysRange } from '@/components/ui/DateRangeFilter'
import { FilterDisclosure } from '@/components/ui/FilterDisclosure'
import { Pagination } from '@/components/ui/Pagination'
import { SelectField } from '@/components/ui/SelectField'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'

import { useAuditActions, useAuditLogs } from '../hooks'
import { isRangeValid, RESOURCE_LABELS } from '../labels'
import type { AuditFilters } from '../types'
import { ActorFilter } from './ActorFilter'
import { AuditRows } from './AuditRows'
import { AuditTable } from './AuditTable'

const PAGE_SIZE = 20

/**
 * Mặc định 7 ngày qua (như Nhật ký email): nhật ký thay đổi chỉ tăng, để trống khoảng ngày sẽ tải cả lịch sử. Người
 * dùng vẫn có thể xóa hai ô ngày để xem tất cả nếu chủ động muốn.
 */
function defaultFilters(): AuditFilters {
  return { action: '', resource: '', actorId: '', ...lastDaysRange(7) }
}

/** Phần "Nhật ký thay đổi": lọc theo hành động, đối tượng, người thực hiện và khoảng ngày; mở từng dòng để xem từ → thành. */
export function ChangeLogPanel() {
  const [filters, setFilters] = useState<AuditFilters>(defaultFilters)
  const [page, setPage] = useState(1)
  const actions = useAuditActions()
  const defaults = defaultFilters()
  const rangeChanged = filters.from !== defaults.from || filters.to !== defaults.to
  const activeCount =
    (rangeChanged ? 1 : 0) +
    (filters.action !== '' ? 1 : 0) +
    (filters.resource !== '' ? 1 : 0) +
    (filters.actorId !== '' ? 1 : 0)
  const rangeValid = isRangeValid(filters.from, filters.to)

  const { data, error, isPending, refetch } = useAuditLogs(filters, { page, limit: PAGE_SIZE }, rangeValid)

  function update(patch: Partial<AuditFilters>) {
    setFilters((current) => ({ ...current, ...patch }))
    setPage(1)
  }

  function reset() {
    setFilters(defaultFilters())
    setPage(1)
  }

  return (
    <section aria-label="Nhật ký thay đổi" className="flex flex-col gap-4">
      <FilterDisclosure
        activeCount={activeCount}
        summary={describeDateRange(filters)}
        forceOpen={!rangeValid}
        onReset={activeCount > 0 ? reset : undefined}
      >
        <div className="flex flex-col gap-4">
          <div className="grid gap-3 sm:grid-cols-2">
            <SelectField label="Hành động" value={filters.action} onChange={(e) => update({ action: e.target.value })}>
              <option value="">Tất cả</option>
              {(actions.data ?? []).map((option) => (
                <option key={option.code} value={option.code}>
                  {option.label}
                </option>
              ))}
            </SelectField>
            <SelectField label="Đối tượng" value={filters.resource} onChange={(e) => update({ resource: e.target.value })}>
              <option value="">Tất cả</option>
              {Object.entries(RESOURCE_LABELS).map(([code, label]) => (
                <option key={code} value={code}>
                  {label}
                </option>
              ))}
            </SelectField>
          </div>
          <ActorFilter value={filters.actorId} onChange={(actorId) => update({ actorId })} />
          <DateRangeFilter value={{ from: filters.from, to: filters.to }} onChange={(range) => update(range)} />
        </div>
      </FilterDisclosure>

      <Results
        data={data}
        error={error}
        isPending={isPending}
        rangeValid={rangeValid}
        hasOtherFilters={activeCount - (rangeChanged ? 1 : 0) > 0}
        canReset={activeCount > 0}
        onRetry={() => void refetch()}
        onReset={reset}
        onWiden={() => update(lastDaysRange(30))}
        onPageChange={setPage}
      />
    </section>
  )
}

interface ResultsProps {
  data: ReturnType<typeof useAuditLogs>['data']
  error: unknown
  isPending: boolean
  rangeValid: boolean
  /** Có lọc hành động/đối tượng/người thực hiện (ngoài khoảng ngày). */
  hasOtherFilters: boolean
  /** Bộ lọc đang khác mặc định, nên "Về mặc định" có ý nghĩa. */
  canReset: boolean
  onRetry: () => void
  onReset: () => void
  onWiden: () => void
  onPageChange: (page: number) => void
}

/** Vùng kết quả: đang tải, lỗi, trống hoặc danh sách (bảng cho màn rộng, hàng xếp chồng cho điện thoại). */
function Results({ data, error, isPending, rangeValid, hasOtherFilters, canReset, onRetry, onReset, onWiden, onPageChange }: ResultsProps) {
  // Truy vấn tắt khi ngày kết thúc trước ngày bắt đầu (react-query khi đó vẫn báo `isPending`), nên kiểm tra trước.
  // Khoảng để trống là hợp lệ (xem tất cả) và không rơi vào nhánh này.
  if (!rangeValid && !data) return <EmptyState message="Ngày kết thúc đang trước ngày bắt đầu. Hãy sửa lại khoảng ngày để xem nhật ký." />
  if (isPending && !data) return <LoadingState label="Đang tải nhật ký…" />
  if (error && !data) return <ErrorState message={getErrorMessage(error)} onRetry={onRetry} />
  if (!data) return null

  return (
    <>
      {error !== null && error !== undefined && (
        <p role="alert" className="text-label font-medium text-danger">
          {getErrorMessage(error)} Đang hiển thị dữ liệu lần tải trước.
        </p>
      )}
      {data.items.length === 0 ? (
        <EmptyState
          message={hasOtherFilters ? 'Không có bản ghi nào khớp bộ lọc hiện tại.' : 'Chưa có thay đổi nào trong khoảng ngày đã chọn.'}
          action={
            canReset ? (
              <Button variant="secondary" onClick={onReset}>
                Về mặc định
              </Button>
            ) : (
              <Button variant="secondary" onClick={onWiden}>
                Xem 30 ngày qua
              </Button>
            )
          }
        />
      ) : (
        <>
          <p aria-live="polite" className="text-label text-ink-muted tabular-nums">
            {data.total} bản ghi, mới nhất trước
          </p>
          <div className="hidden md:block">
            <AuditTable items={data.items} />
          </div>
          <div className="md:hidden">
            <AuditRows items={data.items} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={onPageChange} />
        </>
      )}
    </>
  )
}
