import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useLoginLogs } from '../hooks'
import { isRangeValid } from '../labels'
import type { LoginFilters } from '../types'
import { DateRangeFields } from './DateRangeFields'
import { LoginLogRows } from './LoginLogRows'
import { LoginLogTable } from './LoginLogTable'

const PAGE_SIZE = 20

const RESULT_OPTIONS: ReadonlyArray<{ value: LoginFilters['result']; label: string }> = [
  { value: '', label: 'Tất cả' },
  { value: 'success', label: 'Thành công' },
  { value: 'failed', label: 'Thất bại' },
]

/** Phần "Nhật ký đăng nhập": lọc theo email, kết quả và khoảng ngày để phát hiện dò mật khẩu. */
export function LoginLogPanel() {
  const [email, setEmail] = useState('')
  const [result, setResult] = useState<LoginFilters['result']>('')
  const [range, setRange] = useState({ from: '', to: '' })
  const [page, setPage] = useState(1)
  const debouncedEmail = useDebouncedValue(email)
  const filters: LoginFilters = { email: debouncedEmail, result, from: range.from, to: range.to }
  const hasFilters = email.trim() !== '' || result !== '' || range.from !== '' || range.to !== ''

  const { data, error, isPending, refetch } = useLoginLogs(filters, { page, limit: PAGE_SIZE }, isRangeValid(range.from, range.to))

  function clearFilters() {
    setEmail('')
    setResult('')
    setRange({ from: '', to: '' })
    setPage(1)
  }

  return (
    <section aria-label="Nhật ký đăng nhập" className="flex flex-col gap-4">
      <div role="group" aria-label="Lọc theo kết quả đăng nhập" className="flex flex-wrap gap-2">
        {RESULT_OPTIONS.map((option) => (
          <button
            key={option.value || 'all'}
            type="button"
            aria-pressed={result === option.value}
            onClick={() => {
              setResult(option.value)
              setPage(1)
            }}
            className={`inline-flex min-h-11 items-center rounded-md border px-3 text-label font-medium transition-colors md:min-h-10 ${
              result === option.value
                ? 'border-accent bg-accent-soft text-accent-strong'
                : 'border-line bg-surface text-ink hover:bg-canvas'
            }`}
          >
            {option.label}
          </button>
        ))}
      </div>

      <div className="grid gap-3 sm:grid-cols-3">
        <TextField
          label="Email"
          type="search"
          placeholder="Một phần địa chỉ email"
          value={email}
          onChange={(event) => {
            setEmail(event.target.value)
            setPage(1)
          }}
        />
        <DateRangeFields
          from={range.from}
          to={range.to}
          onChange={(next) => {
            setRange(next)
            setPage(1)
          }}
        />
      </div>

      {isPending && !data && <LoadingState label="Đang tải nhật ký đăng nhập…" />}
      {error && !data && <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />}
      {!isPending && !error && !data && <EmptyState message="Hãy chọn khoảng ngày hợp lệ để xem nhật ký." />}
      {data && (
        <>
          {error && (
            <p role="alert" className="text-label font-medium text-danger">
              {getErrorMessage(error)} Đang hiển thị dữ liệu lần tải trước.
            </p>
          )}
          {data.items.length === 0 ? (
            <EmptyState
              message={hasFilters ? 'Không có lần đăng nhập nào khớp bộ lọc hiện tại.' : 'Chưa có lần đăng nhập nào được ghi lại.'}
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
              <p aria-live="polite" className="text-label text-ink-muted tabular-nums">
                {data.total} lần đăng nhập, mới nhất trước
              </p>
              <div className="hidden md:block">
                <LoginLogTable items={data.items} />
              </div>
              <div className="md:hidden">
                <LoginLogRows items={data.items} />
              </div>
              <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
            </>
          )}
        </>
      )}
    </section>
  )
}
