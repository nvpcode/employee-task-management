import { useState } from 'react'

import { Button } from '@/components/ui/Button'
import { AlertCircleIcon } from '@/components/ui/icons'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { Pagination } from '@/components/ui/Pagination'
import { EmptyState, ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { TextField } from '@/components/ui/TextField'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'

import { defaultRange, isRangeValid } from '../date-range'
import { useNotificationSummary, useNotifications, useRetryNotification } from '../hooks'
import type { DateRange, NotificationLog, NotificationSummary, StatusFilterValue } from '../types'
import { NotificationRows } from './NotificationRows'
import { NotificationTable } from './NotificationTable'
import { RulesPanel } from './RulesPanel'
import { SendStatusFilter } from './SendStatusFilter'

const PAGE_SIZE = 20

/** Một câu tóm tắt thay cho dãy thẻ số: bao nhiêu thông báo đã gửi thành công trên tổng số. */
function summarize(summary: NotificationSummary): string {
  if (summary.total === 0) return 'Không có thông báo nào trong khoảng ngày này.'
  return `Đã gửi ${summary.sent}/${summary.total} thông báo.`
}

interface Notice {
  tone: 'success' | 'error'
  text: string
}

/**
 * Màn "Nhật ký email" cho quản lý/ADMIN (docs/spec.md §3.7, §10): kết quả gửi email nhắc, lọc theo trạng thái và ngày.
 * Phạm vi do backend quyết định. ADMIN có thêm "Gửi lại" cho thông báo thất bại và khu vực "Quy tắc nhắc".
 */
export function NotificationsView() {
  const me = useCurrentUser()
  const isAdmin = me.role === 'ADMIN'

  const [range, setRange] = useState<DateRange>(defaultRange)
  const [status, setStatus] = useState<StatusFilterValue>('')
  const [page, setPage] = useState(1)
  const [notice, setNotice] = useState<Notice | null>(null)

  const rangeValid = isRangeValid(range)
  const reversed = range.from !== '' && range.to !== '' && range.from > range.to
  const list = useNotifications({ status, range }, { page, limit: PAGE_SIZE }, rangeValid)
  const summary = useNotificationSummary(range, rangeValid)
  const retry = useRetryNotification()
  const retryingId = retry.isPending ? (retry.variables ?? null) : null

  function changeRange(next: DateRange) {
    setRange(next)
    setPage(1)
  }

  function handleRetry(log: NotificationLog) {
    setNotice(null)
    const who = log.recipient_name ?? log.recipient_email
    retry.mutate(log.id, {
      onSuccess: () =>
        setNotice({ tone: 'success', text: `Đã đặt lại thông báo gửi tới ${who}. Hệ thống sẽ gửi lại trong vài phút.` }),
      onError: (error) => setNotice({ tone: 'error', text: getErrorMessage(error) }),
    })
  }

  const data = list.data
  const summaryData = summary.data

  return (
    <div className="flex flex-col gap-6">
      <section className="flex flex-col gap-4">
        <div className="grid gap-3 sm:grid-cols-2 sm:max-w-xl">
          <TextField
            label="Từ ngày"
            type="date"
            value={range.from}
            max={range.to || undefined}
            onChange={(event) => changeRange({ from: event.target.value, to: range.to })}
          />
          <TextField
            label="Đến ngày"
            type="date"
            value={range.to}
            min={range.from || undefined}
            error={reversed ? 'Ngày kết thúc phải sau hoặc bằng ngày bắt đầu.' : undefined}
            onChange={(event) => changeRange({ from: range.from, to: event.target.value })}
          />
        </div>

        <div className="flex flex-col gap-1.5">
          {summaryData && (
            <p aria-live="polite" className="text-label text-ink-muted tabular-nums">
              {summarize(summaryData)}
            </p>
          )}
          {summaryData && summaryData.needs_manual > 0 && (
            <p className="inline-flex items-center gap-2 text-label font-medium text-danger">
              <AlertCircleIcon className="size-4" />
              {summaryData.needs_manual} thông báo thất bại cần xử lý thủ công
              {isAdmin ? ': bấm "Gửi lại" hoặc kiểm tra email trong hồ sơ người nhận.' : '. Hãy báo Quản trị viên.'}
            </p>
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

      {notice &&
        (notice.tone === 'error' ? (
          <InlineAlert>{notice.text}</InlineAlert>
        ) : (
          <p role="status" className="rounded-md bg-success-soft px-3 py-2.5 text-label font-medium text-success">
            {notice.text}
          </p>
        ))}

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
                  ) : undefined
                }
              />
            ) : (
              <>
                <div className="hidden md:block">
                  <NotificationTable items={data.items} retryingId={retryingId} onRetry={handleRetry} />
                </div>
                <div className="md:hidden">
                  <NotificationRows items={data.items} retryingId={retryingId} onRetry={handleRetry} />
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
