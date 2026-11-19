import { useRef, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { CheckCircleIcon, MinusCircleIcon } from '@/components/ui/icons'
import { InlineConfirm } from '@/components/ui/InlineConfirm'
import { StatusLabel } from '@/components/ui/StatusLabel'
import { SuccessNotice } from '@/components/ui/SuccessNotice'
import { TimeField24 } from '@/components/ui/TimeField24'
import { getErrorMessage } from '@/lib/api/errors'

import { useUpdateRule } from '../hooks'
import type { NotificationRule } from '../types'

/**
 * Hậu quả khi tắt, nói theo người bị ảnh hưởng. Căn cứ backend: Beat chạy mỗi phút và đọc quy tắc đang bật từ DB nên
 * hiệu lực trong khoảng một phút; thông báo đã tạo/gửi không bị thu hồi; vì có cửa sổ chạy bù (mặc định 60 phút) nên
 * nếu giờ nhắc hôm nay vừa qua thì người chưa xác nhận cũng không được nhắc bù. Không nêu số người vì không có API nào
 * cho con số đó.
 */
function describeDisableEffect(rule: NotificationRule): string {
  if (rule.recipient_policy === 'manager') {
    return 'Từ lúc này (trong vòng một phút), quản lý sẽ không nhận thư tổng hợp những nhân viên chưa xác nhận, kể cả nhắc bù nếu giờ gửi hôm nay vừa qua. Thư đã gửi không bị thu hồi. Bạn có thể bật lại bất cứ lúc nào.'
  }
  return `Từ lúc này (trong vòng một phút), nhân viên chưa xác nhận sẽ không nhận email ${rule.label.toLowerCase()}, kể cả nhắc bù nếu giờ nhắc hôm nay vừa qua. Email đã gửi không bị thu hồi. Bạn có thể bật lại bất cứ lúc nào.`
}

/**
 * Một quy tắc nhắc. Tắt quy tắc ảnh hưởng mọi nhân viên nên phải xác nhận tại chỗ; bật lại vô hại nên bấm là làm.
 * Giờ chỉ lưu khi bấm "Lưu giờ" để tránh gửi từng ký tự gõ dở. Hai thao tác dùng chung một mutation nên dựa vào
 * `update.variables` để chỉ nút vừa bấm hiện "Đang xử lý…" và lỗi hiện đúng chỗ.
 */
export function RuleRow({ rule }: { rule: NotificationRule }) {
  const update = useUpdateRule(rule.code)
  // `null` khi hai ô giờ/phút chưa hợp lệ (xem `TimeField24`).
  const [draftTime, setDraftTime] = useState<string | null>(rule.time)
  const [confirmingDisable, setConfirmingDisable] = useState(false)
  const toggleRef = useRef<HTMLDivElement>(null)
  const timeValid = draftTime !== null
  const dirty = draftTime !== rule.time

  const lastWasToggle = update.variables?.enabled !== undefined
  const togglePending = update.isPending && lastWasToggle
  const timePending = update.isPending && !lastWasToggle
  const toggleError = update.isError && lastWasToggle ? getErrorMessage(update.error) : null
  const timeError = update.isError && !lastWasToggle ? getErrorMessage(update.error) : null

  function setEnabled(enabled: boolean) {
    update.mutate({ enabled }, { onSuccess: () => setConfirmingDisable(false) })
  }

  return (
    <li className="flex max-w-2xl flex-col gap-3 px-4 py-4 md:px-5">
      {/* Dòng đầu: tên + trạng thái + công tắc cùng một phía, để thấy ngay quy tắc nào đang bật và bấm ở đâu để đổi. */}
      <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
        <p className="font-medium text-ink">{rule.label}</p>
        {/* Biểu tượng + chữ + màu như mọi nhãn trạng thái; cả hai dạng "im lặng" vì đây là trạng thái cấu hình, không phải ngoại lệ. */}
        {rule.enabled ? (
          <StatusLabel tone="success" emphasis="quiet" icon={<CheckCircleIcon className="size-4" />}>
            Đang bật
          </StatusLabel>
        ) : (
          <StatusLabel tone="quiet" emphasis="quiet" icon={<MinusCircleIcon className="size-4" />}>
            Đang tắt
          </StatusLabel>
        )}
        <div ref={toggleRef}>
          {!confirmingDisable &&
            (rule.enabled ? (
              <Button
                variant="secondary"
                disabled={update.isPending}
                onClick={() => {
                  update.reset()
                  setConfirmingDisable(true)
                }}
              >
                Tắt quy tắc
              </Button>
            ) : (
              // Bật lại là thao tác an toàn và là việc cần làm tiếp theo nên nổi hơn nút "Tắt quy tắc".
              <Button loading={togglePending} disabled={update.isPending} onClick={() => setEnabled(true)}>
                Bật quy tắc
              </Button>
            ))}
        </div>
      </div>

      <p className="-mt-1 max-w-prose text-label text-ink-muted">{rule.description}</p>

      <div className="flex flex-col gap-3">
        <InlineConfirm
          open={confirmingDisable}
          title={`Tắt quy tắc “${rule.label}”?`}
          confirmLabel="Xác nhận tắt"
          pending={togglePending}
          error={toggleError}
          errorHint="Quy tắc vẫn đang bật. Thử lại, hoặc tải lại trang nếu lỗi vẫn còn."
          onConfirm={() => setEnabled(false)}
          onCancel={() => {
            update.reset()
            setConfirmingDisable(false)
          }}
          returnFocusRef={toggleRef}
        >
          {describeDisableEffect(rule)}
        </InlineConfirm>

        {toggleError && !confirmingDisable && (
          <p role="alert" className="text-meta font-medium text-danger">
            {toggleError}
          </p>
        )}
      </div>

      {/* Dòng cuối, cùng cột đọc với mô tả: ô giờ rồi nút lưu; điện thoại xếp dọc. */}
      <div className="flex flex-col gap-2">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
          {/* `key` theo giờ đã lưu: sau khi lưu hoặc dữ liệu đổi, hai ô nhập đặt lại đúng giá trị mới. */}
          <TimeField24
            key={rule.time}
            label="Giờ nhắc (24 giờ)"
            accessibleName={`Giờ nhắc “${rule.label}”`}
            initialValue={rule.time}
            onChange={(value) => {
              setDraftTime(value)
              update.reset()
            }}
          />
          <Button
            variant="secondary"
            loading={timePending}
            disabled={!dirty || !timeValid || update.isPending}
            onClick={() => draftTime && update.mutate({ time: draftTime })}
            className="sm:self-end"
          >
            Lưu giờ
          </Button>
        </div>
        {timeError && (
          <p role="alert" className="text-meta font-medium text-danger">
            {timeError}
          </p>
        )}
        {/* Chỉ sau khi đổi giờ: trước đây bật/tắt quy tắc cũng làm hiện "Đã lưu." cạnh ô giờ khiến tưởng giờ vừa được lưu. */}
        {update.isSuccess && !lastWasToggle && !dirty && <SuccessNotice>Đã lưu giờ nhắc.</SuccessNotice>}
      </div>
    </li>
  )
}
