import { useState } from 'react'

import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useEmployees } from '../hooks'
import type { EmploymentStatus } from '../types'
import { EmployeeTable } from './EmployeeTable'

const PAGE_SIZE = 20

/** Danh sách nhân viên có tìm kiếm, lọc trạng thái và phân trang. */
export function EmployeeListView() {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<EmploymentStatus | ''>('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)

  const { data, error, isPending, refetch } = useEmployees(
    { q: debouncedSearch, status },
    { page, limit: PAGE_SIZE },
  )

  return (
    <section>
      <div className="mb-4 flex flex-wrap gap-3">
        <input
          type="search"
          aria-label="Tìm nhân viên"
          placeholder="Tìm theo tên, email, mã nhân viên"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(1) // đổi bộ lọc thì về trang đầu
          }}
          className="h-10 min-w-64 flex-1 rounded-md border border-line bg-surface px-3 text-sm"
        />
        <select
          aria-label="Lọc theo trạng thái"
          value={status}
          onChange={(event) => {
            setStatus(event.target.value as EmploymentStatus | '')
            setPage(1)
          }}
          className="h-10 rounded-md border border-line bg-surface px-3 text-sm"
        >
          <option value="">Tất cả trạng thái</option>
          <option value="active">Đang làm việc</option>
          <option value="inactive">Đã nghỉ</option>
        </select>
      </div>

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState message="Không có nhân viên nào khớp bộ lọc." />
      ) : (
        <>
          <EmployeeTable employees={data.items} />
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
