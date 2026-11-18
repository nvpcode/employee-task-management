import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useDepartments } from '../hooks'
import { DepartmentRows } from './DepartmentRows'
import { DepartmentTable } from './DepartmentTable'

const PAGE_SIZE = 20

/** Danh sách phòng ban có tìm kiếm và phân trang. Bảng cho màn hình rộng, hàng xếp chồng cho điện thoại. */
export function DepartmentListView() {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)
  const hasFilters = search.trim() !== ''

  const { data, error, isPending, refetch } = useDepartments({ q: debouncedSearch }, { page, limit: PAGE_SIZE })

  return (
    <section>
      <div className="mb-5 max-w-md">
        <TextField
          label="Tìm kiếm"
          type="search"
          placeholder="Mã hoặc tên phòng ban"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(1) // đổi bộ lọc thì về trang đầu
          }}
        />
      </div>

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          message={hasFilters ? 'Không có phòng ban nào khớp từ khóa.' : 'Chưa có phòng ban nào.'}
          action={
            hasFilters ? (
              <Button variant="secondary" onClick={() => setSearch('')}>
                Xóa bộ lọc
              </Button>
            ) : undefined
          }
        />
      ) : (
        <>
          <p aria-live="polite" className="mb-3 text-label text-ink-muted">
            {data.total} phòng ban
          </p>
          <div className="hidden md:block">
            <DepartmentTable departments={data.items} />
          </div>
          <div className="md:hidden">
            <DepartmentRows departments={data.items} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
