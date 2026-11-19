import { useState } from 'react'

import { Button } from '@/components/ui/Button'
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
import { DateRangeFields } from './DateRangeFields'

const PAGE_SIZE = 20
const EMPTY_FILTERS: AuditFilters = { action: '', resource: '', actorId: '', from: '', to: '' }

/** Phần "Nhật ký thay đổi": lọc theo hành động, đối tượng, người thực hiện và khoảng ngày; mở từng dòng để xem từ → thành. */
export function ChangeLogPanel() {
  const [filters, setFilters] = useState<AuditFilters>(EMPTY_FILTERS)
  const [page, setPage] = useState(1)
  const actions = useAuditActions()
  const hasFilters = Object.values(filters).some((value) => value !== '')

  const { data, error, isPending, refetch } = useAuditLogs(filters, { page, limit: PAGE_SIZE }, isRangeValid(filters.from, filters.to))

  function update(patch: Partial<AuditFilters>) {
    setFilters((current) => ({ ...current, ...patch }))
    setPage(1)
  }

  return (
    <section aria-label="Nhật ký thay đổi" className="flex flex-col gap-4">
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
      <div className="grid gap-3 sm:grid-cols-2">
        <DateRangeFields from={filters.from} to={filters.to} onChange={(range) => update(range)} />
      </div>

      <Results
        data={data}
        error={error}
        isPending={isPending}
        hasFilters={hasFilters}
        onRetry={() => void refetch()}
        onClear={() => {
          setFilters(EMPTY_FILTERS)
          setPage(1)
        }}
        onPageChange={setPage}
      />
    </section>
  )
}

interface ResultsProps {
  data: ReturnType<typeof useAuditLogs>['data']
  error: unknown
  isPending: boolean
  hasFilters: boolean
  onRetry: () => void
  onClear: () => void
  onPageChange: (page: number) => void
}

/** Vùng kết quả: đang tải, lỗi, trống hoặc danh sách (bảng cho màn rộng, hàng xếp chồng cho điện thoại). */
function Results({ data, error, isPending, hasFilters, onRetry, onClear, onPageChange }: ResultsProps) {
  if (isPending && !data) return <LoadingState label="Đang tải nhật ký…" />
  if (error && !data) return <ErrorState message={getErrorMessage(error)} onRetry={onRetry} />
  if (!data) return <EmptyState message="Hãy chọn khoảng ngày hợp lệ để xem nhật ký." />

  return (
    <>
      {error !== null && error !== undefined && (
        <p role="alert" className="text-label font-medium text-danger">
          {getErrorMessage(error)} Đang hiển thị dữ liệu lần tải trước.
        </p>
      )}
      {data.items.length === 0 ? (
        <EmptyState
          message={hasFilters ? 'Không có bản ghi nào khớp bộ lọc hiện tại.' : 'Chưa có thay đổi nào được ghi lại.'}
          action={
            hasFilters ? (
              <Button variant="secondary" onClick={onClear}>
                Xóa bộ lọc
              </Button>
            ) : undefined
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
