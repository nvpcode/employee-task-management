import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useDepartments } from '../hooks'
import type { Department } from '../types'
import { DepartmentRows } from './DepartmentRows'
import { DepartmentTable } from './DepartmentTable'

const PAGE_SIZE = 20

interface DepartmentListViewProps {
  /** Thông báo kết quả của lần tạo/sửa vừa xong. */
  notice: string | null
  onDismissNotice: () => void
  /** Chỉ dùng cho nút trong trạng thái trống; nút "Thêm phòng ban" chính nằm trên header của trang. */
  onCreate: () => void
  onEdit: (department: Department) => void
}

/** Danh sách phòng ban có tìm kiếm và phân trang. Bảng cho màn hình rộng, hàng xếp chồng cho điện thoại. */
export function DepartmentListView({ notice, onDismissNotice, onCreate, onEdit }: DepartmentListViewProps) {
  const [search, setSearch] = useState('')
  const [page, setPage] = useState(1)
  const debouncedSearch = useDebouncedValue(search)
  const hasFilters = search.trim() !== ''

  const { data, error, isPending, refetch } = useDepartments({ q: debouncedSearch }, { page, limit: PAGE_SIZE })

  return (
    <section>
      {notice && (
        <SuccessNotice className="mb-4" onDismiss={onDismissNotice}>
          {notice}
        </SuccessNotice>
      )}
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
            ) : (
              <Button onClick={onCreate}>Thêm phòng ban đầu tiên</Button>
            )
          }
        />
      ) : (
        <>
          <p aria-live="polite" className="mb-3 text-label text-ink-muted">
            {data.total} phòng ban
          </p>
          <div className="hidden md:block">
            <DepartmentTable departments={data.items} onEdit={onEdit} />
          </div>
          <div className="md:hidden">
            <DepartmentRows departments={data.items} onEdit={onEdit} />
          </div>
          <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
        </>
      )}
    </section>
  )
}
