import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { DateRangeFilter, describeDateRange, lastDaysRange, type DateRange } from '@/components/ui/DateRangeFilter'
import { FilterDisclosure } from '@/components/ui/FilterDisclosure'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'
import { useDebouncedValue } from '@/lib/use-debounced-value'

import { useLoginLogs } from '../hooks'
import { isRangeValid } from '../labels'
import type { LoginFilters } from '../types'
import { LoginLogRows } from './LoginLogRows'
import { LoginLogTable } from './LoginLogTable'

const PAGE_SIZE = 20

const RESULT_OPTIONS: ReadonlyArray<{ value: LoginFilters['result']; label: string }> = [
  { value: '', label: 'Tất cả' },
  { value: 'success', label: 'Thành công' },
  { value: 'failed', label: 'Thất bại' },
]

/**
 * Mặc định 7 ngày qua (như Nhật ký email), không để trống: nhật ký đăng nhập chỉ tăng, để trống sẽ tải cả lịch sử.
 * Người dùng vẫn có thể xóa hai ô ngày để xem tất cả nếu chủ động muốn.
 */
function defaultRange(): DateRange {
  return lastDaysRange(7)
}

/**
 * Phần "Nhật ký đăng nhập": lọc theo email, kết quả và khoảng ngày để phát hiện dò mật khẩu. Ô email và nút kết quả là
 * bộ lọc chính nên luôn hiện; chỉ phần ngày thu gọn trên điện thoại.
 */
export function LoginLogPanel() {
  const [email, setEmail] = useState('')
  const [result, setResult] = useState<LoginFilters['result']>('')
  const [range, setRange] = useState<DateRange>(defaultRange)
  const [page, setPage] = useState(1)
  const debouncedEmail = useDebouncedValue(email)
  const filters: LoginFilters = { email: debouncedEmail, result, from: range.from, to: range.to }
  const defaults = defaultRange()
  const rangeChanged = range.from !== defaults.from || range.to !== defaults.to
  const hasOtherFilters = email.trim() !== '' || result !== ''
  const canReset = rangeChanged || hasOtherFilters
  const rangeValid = isRangeValid(range.from, range.to)

  const { data, error, isPending, refetch } = useLoginLogs(filters, { page, limit: PAGE_SIZE }, rangeValid)

  function clearFilters() {
    setEmail('')
    setResult('')
    setRange(defaultRange())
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

      <div className="max-w-md">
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
      </div>

      <FilterDisclosure
        activeCount={rangeChanged ? 1 : 0}
        summary={describeDateRange(range)}
        forceOpen={!rangeValid}
        onReset={canReset ? clearFilters : undefined}
      >
        <DateRangeFilter
          value={range}
          onChange={(next) => {
            setRange(next)
            setPage(1)
          }}
        />
      </FilterDisclosure>

      {/* Truy vấn tắt khi ngày kết thúc trước ngày bắt đầu (react-query khi đó vẫn báo `isPending`), nên xét trước. */}
      {!rangeValid && !data && (
        <EmptyState message="Ngày kết thúc đang trước ngày bắt đầu. Hãy sửa lại khoảng ngày để xem nhật ký." />
      )}
      {rangeValid && isPending && !data && <LoadingState label="Đang tải nhật ký đăng nhập…" />}
      {rangeValid && error && !data && <ErrorState message={getErrorMessage(error)} onRetry={() => void refetch()} />}
      {data && (
        <>
          {error && (
            <p role="alert" className="text-label font-medium text-danger">
              {getErrorMessage(error)} Đang hiển thị dữ liệu lần tải trước.
            </p>
          )}
          {data.items.length === 0 ? (
            <EmptyState
              message={hasOtherFilters ? 'Không có lần đăng nhập nào khớp bộ lọc hiện tại.' : 'Chưa có lần đăng nhập nào trong khoảng ngày đã chọn.'}
              action={
                canReset ? (
                  <Button variant="secondary" onClick={clearFilters}>
                    Về mặc định
                  </Button>
                ) : (
                  <Button
                    variant="secondary"
                    onClick={() => {
                      setRange(lastDaysRange(30))
                      setPage(1)
                    }}
                  >
                    Xem 30 ngày qua
                  </Button>
                )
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
