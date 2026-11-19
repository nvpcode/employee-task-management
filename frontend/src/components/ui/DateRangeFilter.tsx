import type { ReactNode } from 'react'

import { addDays, formatDayMonth, todayInBusinessTz } from '@/lib/business-date'

import { TextField } from './TextField'

/** Khoảng ngày nghiệp vụ, hai đầu dạng `YYYY-MM-DD`; chuỗi rỗng là chưa chọn. */
export interface DateRange {
  from: string
  to: string
}

/** Một lựa chọn nhanh: `days` ngày kết thúc hôm nay, tính cả hôm nay (1 = chỉ hôm nay). */
export interface QuickRange {
  label: string
  days: number
}

export const DEFAULT_QUICK_RANGES: ReadonlyArray<QuickRange> = [
  { label: 'Hôm nay', days: 1 },
  { label: '7 ngày qua', days: 7 },
  { label: '30 ngày qua', days: 30 },
]

/** Khoảng `days` ngày kết thúc hôm nay theo giờ nghiệp vụ (không theo đồng hồ máy khách), tính cả hai đầu. */
export function lastDaysRange(days: number): DateRange {
  const today = todayInBusinessTz()
  return { from: addDays(today, -(days - 1)), to: today }
}

/**
 * Khoảng ngày nói bằng chữ cho dòng `summary` của `FilterDisclosure`, để vùng lọc đang đóng vẫn cho biết đang xem gì.
 * Một đầu để trống là không giới hạn phía đó; cả hai trống là mọi ngày.
 */
export function describeDateRange({ from, to }: DateRange): string {
  const today = todayInBusinessTz()
  if (!from && !to) return 'Mọi ngày'
  if (!to) return `Từ ${formatDayMonth(from)}`
  if (!from) return `Đến ${formatDayMonth(to)}`
  if (from === to) return from === today ? 'Hôm nay' : formatDayMonth(from)
  return `${formatDayMonth(from)} – ${formatDayMonth(to)}`
}

export interface DateRangeRules {
  /** true: phải chọn đủ hai đầu. false (mặc định): bỏ trống một hoặc hai đầu nghĩa là không giới hạn phía đó. */
  required?: boolean
  /** Số ngày tối đa (tính cả hai đầu), khớp giới hạn của backend để chặn sớm thay vì chờ API từ chối. */
  maxDays?: number
}

/**
 * Lỗi tiếng Việt của khoảng ngày, null nếu dùng được. Nơi dùng gọi cùng hàm này với cùng luật đã truyền cho
 * `DateRangeFilter` để quyết định có gọi API hay không; backend vẫn kiểm tra lại.
 */
export function validateDateRange({ from, to }: DateRange, { required = false, maxDays }: DateRangeRules = {}): string | null {
  if (required && (!from || !to)) return 'Hãy chọn cả ngày bắt đầu và ngày kết thúc.'
  if (from && to && to < from) return 'Ngày kết thúc không được trước ngày bắt đầu.'
  // So chuỗi `YYYY-MM-DD` là so đúng thứ tự ngày, nên không cần đổi sang số ngày.
  if (maxDays !== undefined && from && to && to > addDays(from, maxDays - 1)) {
    return `Chỉ xem được tối đa ${maxDays} ngày mỗi lần.`
  }
  return null
}

interface DateRangeFilterProps extends DateRangeRules {
  value: DateRange
  onChange: (next: DateRange) => void
  /** Lựa chọn nhanh; mảng rỗng thì không hiện nhóm nút. */
  quickRanges?: ReadonlyArray<QuickRange>
  /** Ô lọc khác đặt cùng lưới, sau hai ô ngày (ví dụ phòng ban, nhân viên), để mọi màn có cùng một nhịp cột. */
  children?: ReactNode
}

/**
 * Bộ lọc khoảng ngày dùng chung: nhóm nút chọn nhanh và hai ô "Từ ngày"/"Đến ngày". Mọi màn có lọc theo ngày dùng
 * cùng thành phần này để người dùng gặp một kiểu duy nhất.
 *
 * Nút chọn nhanh là nút bật/tắt (`aria-pressed`) và chỉ được tô khi khoảng hiện tại đúng bằng khoảng của nút; trạng
 * thái được suy ra từ giá trị chứ không lưu riêng, nên người dùng sửa tay một ô ngày thì nút tự hết tô, không bao giờ
 * nói sai khoảng đang xem. Lỗi khoảng ngày hiện ngay dưới ô "Đến ngày".
 */
export function DateRangeFilter({
  value,
  onChange,
  quickRanges = DEFAULT_QUICK_RANGES,
  required,
  maxDays,
  children,
}: DateRangeFilterProps) {
  const error = validateDateRange(value, { required, maxDays })
  const today = todayInBusinessTz()

  return (
    <div className="flex flex-col gap-3">
      {quickRanges.length > 0 && (
        <div role="group" aria-label="Chọn nhanh khoảng ngày" className="flex flex-wrap gap-2">
          {quickRanges.map((range) => {
            const selected = value.to === today && value.from === addDays(today, -(range.days - 1))
            return (
              <button
                key={range.days}
                type="button"
                aria-pressed={selected}
                onClick={() => onChange(lastDaysRange(range.days))}
                className={`inline-flex min-h-11 items-center rounded-md border px-3 text-label font-medium transition-colors md:min-h-10 ${
                  selected
                    ? 'border-accent bg-accent-soft text-accent-strong'
                    : 'border-line bg-surface text-ink hover:bg-canvas'
                }`}
              >
                {range.label}
              </button>
            )
          })}
        </div>
      )}

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <TextField
          label="Từ ngày"
          type="date"
          value={value.from}
          max={value.to || undefined}
          onChange={(event) => onChange({ from: event.target.value, to: value.to })}
        />
        <TextField
          label="Đến ngày"
          type="date"
          value={value.to}
          min={value.from || undefined}
          error={error ?? undefined}
          onChange={(event) => onChange({ from: value.from, to: event.target.value })}
        />
        {children}
      </div>
    </div>
  )
}
