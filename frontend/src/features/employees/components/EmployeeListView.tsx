import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { SelectField } from '@/components/ui/SelectField'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useEmployees } from '../hooks'
import type { EmploymentStatus } from '../types'
import { EmployeeRows } from './EmployeeRows'
import { EmployeeTable } from './EmployeeTable'

const PAGE_SIZE = 20

/** Danh sách nhân viên có tìm kiếm, lọc trạng thái và phân trang. Bảng cho màn hình rộng, hàng xếp chồng cho điện thoại. */
export function EmployeeListView() {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState<EmploymentStatus | ''>('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)
  const hasFilters = search.trim() !== '' || status !== ''

  const { data, error, isPending, refetch } = useEmployees(
    { q: debouncedSearch, status },
    { page, limit: PAGE_SIZE },
  )

  function clearFilters() {
    setSearch('')
    setStatus('')
    setPage(1)
  }

  return (
    <section>
      <div className="mb-5 grid gap-3 sm:grid-cols-[minmax(0,1fr)_14rem]">
        <TextField
          label="Tìm kiếm"
          type="search"
          placeholder="Tên, email hoặc mã nhân viên"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value)
            setPage(1) // đổi bộ lọc thì về trang đầu
          }}
        />
        <SelectField
          label="Trạng thái"
          value={status}
          onChange={(event) => {
            setStatus(event.target.value as EmploymentStatus | '')
            setPage(1)
          }}
        >
          <option value="">Tất cả</option>
          <option value="active">Đang làm việc</option>
          <option value="inactive">Đã nghỉ</option>
        </SelectField>
      </div>

      {isPending ? (
        <LoadingState />
      ) : error ? (
        <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />
      ) : !data || data.items.length === 0 ? (
        <EmptyState
          message={hasFilters ? 'Không có nhân viên nào khớp bộ lọc hiện tại.' : 'Chưa có nhân viên nào.'}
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
          <p aria-live="polite" className="mb-3 text-label text-ink-muted">
            {data.total} nhân viên
          </p>
          <div className="hidden md:block">
            <EmployeeTable employees={data.items} />
          </div>
          <div className="md:hidden">
            <EmployeeRows employees={data.items} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
