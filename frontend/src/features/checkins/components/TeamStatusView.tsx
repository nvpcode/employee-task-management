import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { formatLongDate } from '@/lib/business-date'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useTeamStatus } from '../hooks'
import type { CheckinStatus, StatusSummary } from '../types'
import { StatusFilter } from './StatusFilter'
import { TeamStatusRows } from './TeamStatusRows'
import { TeamStatusTable } from './TeamStatusTable'

const PAGE_SIZE = 20

/** Một câu tóm tắt thay cho dãy thẻ số: bao nhiêu người đã xác nhận trên số người có nghĩa vụ, và tỷ lệ đúng giờ. */
function summarize(summary: StatusSummary): string {
  if (summary.required === 0) return 'Không ai cần xác nhận trong ngày này.'
  const confirmed = summary.on_time + summary.late
  const rate = summary.on_time_rate === null ? '' : ` · đúng giờ ${Math.round(summary.on_time_rate * 100)}%`
  return `Đã xác nhận ${confirmed}/${summary.required} người${rate}`
}

/**
 * Màn "Nhóm hôm nay" cho quản lý/HR/ADMIN: ai đã xác nhận, ai chưa, ai trễ (docs/spec.md §3.5, §10).
 * Phạm vi do backend quyết định (quản lý thấy nhóm trực tiếp, HR/ADMIN thấy toàn công ty).
 */
export function TeamStatusView() {
  const [date, setDate] = useState('')
  const [status, setStatus] = useState<CheckinStatus | ''>('')
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)
  const hasFilters = status !== '' || search.trim() !== ''

  const { data, error, isPending, refetch } = useTeamStatus(
    { date, status, q: debouncedSearch },
    { page, limit: PAGE_SIZE },
  )

  function clearFilters() {
    setStatus('')
    setSearch('')
    setPage(1)
  }

  if (isPending) return <LoadingState label="Đang tải trạng thái nhóm…" />
  if (error && !data) return <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
  if (!data) return null

  return (
    <section className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <p className="text-label font-medium text-ink">{formatLongDate(data.business_date)}</p>
        <p aria-live="polite" className="text-label text-ink-muted tabular-nums">
          {summarize(data.summary)}
        </p>
      </div>

      <StatusFilter
        value={status}
        summary={data.summary}
        onChange={(value) => {
          setStatus(value)
          setPage(1)
        }}
      />

      <div className="grid gap-3 sm:grid-cols-[minmax(0,1fr)_12rem]">
        <TextField
          label="Tìm kiếm"
          type="search"
          placeholder="Tên hoặc mã nhân viên"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(1)
          }}
        />
        <TextField
          label="Ngày"
          type="date"
          value={date || data.business_date}
          onChange={(event) => {
            setDate(event.target.value)
            setPage(1)
          }}
        />
      </div>

      {error && (
        <p role="alert" className="text-label font-medium text-danger">
          {getErrorMessage(error)} Đang hiển thị dữ liệu lần tải trước.
        </p>
      )}

      {data.items.length === 0 ? (
        <EmptyState
          message={hasFilters ? 'Không có ai khớp bộ lọc hiện tại.' : 'Chưa có nhân viên nào trong phạm vi của bạn.'}
          action={
            hasFilters ? (
              <Button variant="secondary" onClick={clearFilters}>
                Xóa bộ lọc
              </Button>
            ) : undefined
          }
        />
      ) : (
        <>
          <div className="hidden md:block">
            <TeamStatusTable items={data.items} />
          </div>
          <div className="md:hidden">
            <TeamStatusRows items={data.items} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
