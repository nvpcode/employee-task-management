import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import {
  DateRangeFilter,
  describeDateRange,
  lastDaysRange,
  validateDateRange,
  type DateRangeRules,
} from '@/components/ui/DateRangeFilter'
import { FilterDisclosure } from '@/components/ui/FilterDisclosure'
import { AlertCircleIcon } from '@/components/ui/icons'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'

import { useNotificationSummary, useNotifications, useRetryNotification } from '../hooks'
import type { DateRange, NotificationLog, NotificationSummary, RetryFeedback, StatusFilterValue } from '../types'
import { NotificationRows } from './NotificationRows'
import { NotificationTable } from './NotificationTable'
import { RulesPanel } from './RulesPanel'
import { SendStatusFilter } from './SendStatusFilter'

const PAGE_SIZE = 20

/** Mặc định 7 ngày gần nhất (gồm hôm nay): đủ thấy lỗi gần đây mà không tải cả lịch sử; trùng nút "7 ngày qua". */
const DEFAULT_RANGE_DAYS = 7

/** Bắt buộc đủ hai đầu; backend giới hạn tối đa 366 ngày nên chặn sớm tại ô thay vì chờ API từ chối. */
const RANGE_RULES: DateRangeRules = { required: true, maxDays: 366 }

/**
 * Một câu tóm tắt thay cho dãy thẻ số: bao nhiêu thông báo đã gửi thành công trên tổng số. Chỉ dùng khi có ít nhất
 * một thông báo; khoảng ngày trống thì để `EmptyState` của danh sách nói (nó còn kèm nút "Xóa bộ lọc" khi cần).
 */
function summarize(summary: NotificationSummary): string {
  return `Đã gửi ${summary.sent}/${summary.total} thông báo.`
}

/**
 * Phủ trạng thái "đang chờ gửi" lên dòng vừa xếp lịch gửi lại thành công, để nhãn đổi ngay tại dòng mà không đợi lần
 * làm mới dữ liệu. Chỉ phủ khi máy chủ còn báo `failed`: khi dữ liệu mới về (đã là chờ/đang gửi/đã gửi) thì dùng
 * trạng thái thật, không bao giờ che một kết quả mới hơn.
 */
function applyQueuedOverlay(items: NotificationLog[], feedback: Readonly<Record<string, RetryFeedback>>): NotificationLog[] {
  return items.map((log): NotificationLog =>
    feedback[log.id]?.kind === 'queued' && log.status === 'failed'
      ? { ...log, status: 'pending', error_message: null, technical_detail: null }
      : log,
  )
}

/**
 * Màn "Nhật ký email" cho quản lý/ADMIN (docs/spec.md §3.7, §10): kết quả gửi email nhắc, lọc theo trạng thái và ngày.
 * Phạm vi do backend quyết định. ADMIN có thêm "Gửi lại" cho thông báo thất bại và khu vực "Quy tắc nhắc".
 */
export function NotificationsView() {
  const me = useCurrentUser()
  const isAdmin = me.role === 'ADMIN'

  const [range, setRange] = useState<DateRange>(() => lastDaysRange(DEFAULT_RANGE_DAYS))
  const [status, setStatus] = useState<StatusFilterValue>('')
  const [page, setPage] = useState(1)
  const [feedback, setFeedback] = useState<Readonly<Record<string, RetryFeedback>>>({})

  const defaultRange = lastDaysRange(DEFAULT_RANGE_DAYS)
  const rangeChanged = range.from !== defaultRange.from || range.to !== defaultRange.to
  const rangeValid = validateDateRange(range, RANGE_RULES) === null
  // Khoảng đang xem hẹp hơn 30 ngày thì mới gợi ý mở rộng; từ 30 ngày trở lên gợi ý đó vô nghĩa.
  const canWiden = range.from > lastDaysRange(30).from
  const list = useNotifications({ status, range }, { page, limit: PAGE_SIZE }, rangeValid)
  const summary = useNotificationSummary(range, rangeValid)
  const retry = useRetryNotification()
  const retryingId = retry.isPending ? (retry.variables ?? null) : null

  function changeRange(next: DateRange) {
    setRange(next)
    setPage(1)
  }

  /** Đưa cả khoảng ngày lẫn lọc trạng thái về mặc định của màn (7 ngày qua, mọi trạng thái). */
  function resetFilters() {
    setRange(defaultRange)
    setStatus('')
    setPage(1)
  }

  function setRowFeedback(id: string, value: RetryFeedback | null) {
    setFeedback((current) => {
      const next = { ...current }
      if (value) next[id] = value
      else delete next[id]
      return next
    })
  }

  /** Kết quả gắn với đúng dòng vừa bấm (không còn thông báo chung ở đầu danh sách, vì dòng thứ 15 thì không thấy). */
  function handleRetry(log: NotificationLog) {
    setRowFeedback(log.id, null)
    const who = log.recipient_name ?? log.recipient_email
    retry.mutate(log.id, {
      onSuccess: () => setRowFeedback(log.id, { kind: 'queued', recipient: who }),
      onError: (error) => setRowFeedback(log.id, { kind: 'error', message: getErrorMessage(error) }),
    })
  }

  const data = list.data
  const summaryData = summary.data
  const shownItems = data ? applyQueuedOverlay(data.items, feedback) : []
  const dismissFeedback = (log: NotificationLog) => setRowFeedback(log.id, null)

  return (
    <div className="flex flex-col gap-6">
      <section className="flex flex-col gap-4">
        {/* Chip trạng thái bên dưới là bộ lọc chính nên luôn hiện; chỉ phần ngày thu gọn trên điện thoại. */}
        <div role="search" aria-label="Lọc nhật ký theo ngày">
          <FilterDisclosure
            activeCount={rangeChanged ? 1 : 0}
            summary={describeDateRange(range)}
            forceOpen={!rangeValid}
            onReset={rangeChanged || status !== '' ? resetFilters : undefined}
          >
            <DateRangeFilter value={range} onChange={changeRange} {...RANGE_RULES} />
          </FilterDisclosure>
        </div>

        <div className="flex flex-col gap-1.5">
          {/* Ẩn khi tổng bằng 0: trước đây câu tóm tắt và EmptyState cùng nói "không có", hai thông điệp trống một lúc. */}
          {summaryData && summaryData.total > 0 && (
            <p aria-live="polite" className="text-label text-ink-muted tabular-nums">
              {summarize(summaryData)}
            </p>
          )}
          {summaryData && summaryData.needs_manual > 0 && (
            // Tông Cảnh Báo, không phải Nguy Hiểm: đây là việc cần làm, không phải sự cố hệ thống (PRODUCT.md nguyên tắc 5).
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
              <p className="inline-flex items-center gap-2 text-label font-medium text-warning">
                <AlertCircleIcon className="size-4 shrink-0" />
                <span>
                  {summaryData.needs_manual} thông báo thất bại cần xử lý thủ công
                  {isAdmin ? ': bấm "Gửi lại" hoặc kiểm tra email trong hồ sơ người nhận.' : '. Hãy báo Quản trị viên.'}
                </span>
              </p>
              {status !== 'failed' && (
                <button
                  type="button"
                  onClick={() => {
                    setStatus('failed')
                    setPage(1)
                  }}
                  className="inline-flex min-h-11 items-center rounded-md px-2 text-label font-medium text-accent-strong underline underline-offset-2 hover:bg-accent-soft md:min-h-10"
                >
                  Chỉ xem thất bại
                </button>
              )}
            </div>
          )}
          {summary.isError && !summaryData && (
            <p role="alert" className="text-meta font-medium text-danger">
              Không tải được số liệu tóm tắt. {getErrorMessage(summary.error)}
            </p>
          )}
        </div>

        <SendStatusFilter
          value={status}
          summary={summaryData}
          onChange={(value) => {
            setStatus(value)
            setPage(1)
          }}
        />
      </section>

      <section aria-label="Danh sách thông báo">
        {!rangeValid ? (
          <EmptyState message="Chọn khoảng ngày hợp lệ để xem nhật ký." />
        ) : list.isPending ? (
          <LoadingState label="Đang tải nhật ký email…" />
        ) : list.error && !data ? (
          <ErrorState message={getErrorMessage(list.error)} onRetry={() => void list.refetch()} />
        ) : !data ? null : (
          <>
            {list.error && (
              <p role="alert" className="mb-3 text-label font-medium text-danger">
                {getErrorMessage(list.error)} Đang hiển thị dữ liệu lần tải trước.
              </p>
            )}
            {data.items.length === 0 ? (
              <EmptyState
                message={
                  status !== ''
                    ? 'Không có thông báo nào khớp trạng thái này trong khoảng ngày đã chọn.'
                    : 'Chưa có thông báo nào trong khoảng ngày đã chọn.'
                }
                action={
                  status !== '' ? (
                    <Button
                      variant="secondary"
                      onClick={() => {
                        setStatus('')
                        setPage(1)
                      }}
                    >
                      Xóa bộ lọc
                    </Button>
                  ) : canWiden ? (
                    <Button variant="secondary" onClick={() => changeRange(lastDaysRange(30))}>
                      Xem 30 ngày qua
                    </Button>
                  ) : undefined
                }
              />
            ) : (
              <>
                <div className="hidden md:block">
                  <NotificationTable
                    items={shownItems}
                    retryingId={retryingId}
                    feedback={feedback}
                    onRetry={handleRetry}
                    onDismissFeedback={dismissFeedback}
                  />
                </div>
                <div className="md:hidden">
                  <NotificationRows
                    items={shownItems}
                    retryingId={retryingId}
                    feedback={feedback}
                    onRetry={handleRetry}
                    onDismissFeedback={dismissFeedback}
                  />
                </div>
                <Pagination page={data.page} limit={data.limit} total={data.total} onPageChange={setPage} />
              </>
            )}
          </>
        )}
      </section>

      {isAdmin && <RulesPanel />}
    </div>
  )
}
