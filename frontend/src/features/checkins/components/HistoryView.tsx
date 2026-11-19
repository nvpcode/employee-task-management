import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'

import { summarizeHistory } from '../history-labels'
import { DEFAULT_RANGE_DAYS, lastDays, rangeError } from '../history-range'
import { useCheckinHistory } from '../hooks'
import type { HistoryFilters } from '../types'
import { HistoryFilterBar } from './HistoryFilterBar'
import { HistoryRows } from './HistoryRows'
import { HistoryTable } from './HistoryTable'

const PAGE_SIZE = 20

function defaultFilters(): HistoryFilters {
  return { ...lastDays(DEFAULT_RANGE_DAYS), employeeId: '' }
}

/**
 * Màn "Lịch sử xác nhận" (docs/spec.md §3.5): các lần xác nhận đã có, mới nhất trước. Phạm vi do backend quyết định
 * (nhân viên: của mình; quản lý: nhóm trực tiếp; HR/ADMIN: toàn công ty). Người xem nhiều người thấy tên trên mỗi dòng.
 */
export function HistoryView() {
  const user = useCurrentUser()
  const isTeamViewer = user.role !== 'EMPLOYEE'
  const [filters, setFilters] = useState<HistoryFilters>(defaultFilters)
  const [page, setPage] = useState(1)
  const invalidRange = rangeError(filters.from, filters.to)

  const { data, error, isPending, refetch } = useCheckinHistory(filters, { page, limit: PAGE_SIZE }, invalidRange === null)

  function updateFilters(next: HistoryFilters) {
    setFilters(next)
    setPage(1)
  }

  return (
    <section className="flex flex-col gap-4">
      <HistoryFilterBar
        filters={filters}
        canPickEmployee={isTeamViewer}
        rangeError={invalidRange}
        onChange={updateFilters}
      />

      <p className="max-w-prose text-meta text-ink-muted">
        {isTeamViewer
          ? 'Chỉ hiện các ngày đã xác nhận (đúng giờ hoặc trễ). Ngày chưa xác nhận hoặc được miễn trừ không có bản ghi; xem ở "Nhóm hôm nay" hoặc "Tổng quan".'
          : 'Chỉ hiện các ngày bạn đã xác nhận (đúng giờ hoặc trễ). Ngày chưa xác nhận, nghỉ phép hoặc ngày lễ không có bản ghi nên không xuất hiện ở đây.'}
      </p>

      <Results
        data={data}
        error={error}
        isPending={isPending}
        enabled={invalidRange === null}
        showEmployee={isTeamViewer}
        hasEmployeeFilter={filters.employeeId !== ''}
        onRetry={() => void refetch()}
        onClearEmployee={() => updateFilters({ ...filters, employeeId: '' })}
        onPageChange={setPage}
      />
    </section>
  )
}

interface ResultsProps {
  data: ReturnType<typeof useCheckinHistory>['data']
  error: unknown
  isPending: boolean
  enabled: boolean
  showEmployee: boolean
  hasEmployeeFilter: boolean
  onRetry: () => void
  onClearEmployee: () => void
  onPageChange: (page: number) => void
}

/** Vùng kết quả: đang tải, lỗi, trống hoặc danh sách (bảng cho màn rộng, hàng xếp chồng cho điện thoại). */
function Results({
  data,
  error,
  isPending,
  enabled,
  showEmployee,
  hasEmployeeFilter,
  onRetry,
  onClearEmployee,
  onPageChange,
}: ResultsProps) {
  // Khoảng ngày sai: lỗi hiện ngay ở ô ngày; không gọi API nên cũng không có dữ liệu để vẽ.
  if (!enabled && !data) return <EmptyState message="Hãy chọn khoảng ngày hợp lệ để xem lịch sử." />
  if (isPending && !data) return <LoadingState label="Đang tải lịch sử…" />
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
          message="Chưa có lần xác nhận nào trong khoảng ngày này."
          action={
            hasEmployeeFilter ? (
              <Button variant="secondary" onClick={onClearEmployee}>
                Xem tất cả nhân viên
              </Button>
            ) : undefined
          }
        />
      ) : (
        <>
          <p aria-live="polite" className="text-label font-medium text-ink tabular-nums">
            {summarizeHistory(data.items, data.total)}
          </p>
          <div className="hidden md:block">
            <HistoryTable items={data.items} showEmployee={showEmployee} />
          </div>
          <div className="md:hidden">
            <HistoryRows items={data.items} showEmployee={showEmployee} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={onPageChange} />
        </>
      )}
    </>
  )
}
