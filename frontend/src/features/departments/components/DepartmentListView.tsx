import { useState } from 'react'

import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useDepartments } from '../hooks'
import { DepartmentTable } from './DepartmentTable'

const PAGE_SIZE = 20

/** Danh sách phòng ban có tìm kiếm và phân trang. */
export function DepartmentListView() {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)

  const { data, error, isPending, refetch } = useDepartments({ q: debouncedSearch }, { page, limit: PAGE_SIZE })

  return (
    <section>
      <div className="mb-4">
        <input
          type="search"
          aria-label="Tìm phòng ban"
          placeholder="Tìm theo mã hoặc tên phòng ban"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(1) // đổi bộ lọc thì về trang đầu
          }}
          className="h-10 w-full max-w-md rounded-md border border-line bg-surface px-3 text-sm"
        />
      </div>

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState message="Chưa có phòng ban nào." />
      ) : (
        <>
          <DepartmentTable departments={data.items} />
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
