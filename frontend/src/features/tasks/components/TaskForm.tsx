import { useEffect, useId, useRef, useState, type FormEvent } from 'react'

import { Button } from '@/components/ui/Button'
import { InlineAlert } from '@/components/ui/InlineAlert'
import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'
import { getErrorMessage } from '@/lib/api/errors'

import { useCreateTask, useSaveTaskEdits } from '../hooks'
import { ALL_TASK_STATUS_OPTIONS, TASK_PRIORITY_OPTIONS } from '../labels'
import {
  buildCreateInput,
  buildEditDiff,
  emptyFormValues,
  formValuesFromTask,
  validateForm,
  type TaskFormErrors,
  type TaskFormValues,
} from '../task-form-state'
import type { Task, TaskAssignee, TaskPriority, TaskStatus } from '../types'
import { useAssigneeOptions } from '../use-assignee-options'
import { AssigneePicker } from './AssigneePicker'
import { ChecklistEditor } from './ChecklistEditor'

interface TaskFormProps {
  /** Có giá trị: sửa task này; bỏ trống: giao việc mới. */
  task?: Task
  /** Gọi sau khi lưu thành công, kèm câu thông báo để trang hiện cho người dùng. */
  onSaved: (message: string) => void
  onCancel: () => void
}

/**
 * Form giao việc mới hoặc sửa việc, đặt ngay trong trang (không dùng hộp thoại). Khi sửa chỉ gửi phần đã đổi, vì
 * backend phân quyền theo nội dung gửi: người chỉ có quyền tiến độ vẫn đổi được trạng thái.
 */
export function TaskForm({ task, onSaved, onCancel }: TaskFormProps) {
  const headingRef = useRef<HTMLHeadingElement>(null)
  const descriptionId = useId()
  const [values, setValues] = useState<TaskFormValues>(() => (task ? formValuesFromTask(task) : emptyFormValues()))
  const [showErrors, setShowErrors] = useState(false)
  const assignees = useAssigneeOptions()
  const create = useCreateTask()
  const save = useSaveTaskEdits()

  // Đưa tiêu điểm vào form khi mở để người dùng bàn phím/đọc màn hình biết form vừa xuất hiện (và trang cuộn tới đây).
  useEffect(() => headingRef.current?.focus(), [])

  const set = <K extends keyof TaskFormValues>(key: K, value: TaskFormValues[K]) =>
    setValues((current) => ({ ...current, [key]: value }))

  // Người đang được giao nhưng không còn trong danh sách chọn (tài khoản ngừng hoạt động, ngoài nhóm) vẫn phải hiện để không vô tình bị gỡ.
  const knownIds = new Set(assignees.options.map((option) => option.id))
  const extraAssignees: TaskAssignee[] = (task?.assignees ?? []).filter((assignee) => !knownIds.has(assignee.id))
  const pickerOptions = [...assignees.options, ...extraAssignees]

  const errors: TaskFormErrors = showErrors ? validateForm(values) : {}
  const hasErrors = Object.keys(errors).length > 0
  const diff = task ? buildEditDiff(task, values) : null
  const unchanged = diff !== null && Object.keys(diff.changes).length === 0 && diff.checklist === null
  const pending = create.isPending || save.isPending
  const requestError = create.error ?? save.error

  const submit = (event: FormEvent) => {
    event.preventDefault()
    if (pending) return
    if (Object.keys(validateForm(values)).length > 0) {
      setShowErrors(true)
      return
    }
    if (task && diff) {
      save.mutate(
        { taskId: task.id, changes: diff.changes, checklist: diff.checklist },
        { onSuccess: () => onSaved(`Đã lưu thay đổi cho việc "${values.title.trim()}".`) },
      )
    } else {
      create.mutate(buildCreateInput(values), {
        onSuccess: () => onSaved(`Đã giao việc "${values.title.trim()}".`),
      })
    }
  }

  return (
    <form
      onSubmit={submit}
      noValidate
      className="mb-6 flex flex-col gap-4 rounded-lg border border-line bg-surface p-4 md:p-5"
    >
      <h2 ref={headingRef} tabIndex={-1} className="text-heading font-semibold text-ink">
        {task ? 'Sửa việc' : 'Giao việc mới'}
      </h2>

      {hasErrors && <InlineAlert hint="Kiểm tra các ô được đánh dấu bên dưới rồi bấm lưu lại.">Chưa lưu được vì thiếu thông tin.</InlineAlert>}

      <TextField
        label="Tiêu đề"
        required
        maxLength={200}
        value={values.title}
        error={errors.title}
        placeholder="Ví dụ: Chuẩn bị báo cáo doanh thu tháng 11"
        onChange={(event) => set('title', event.target.value)}
      />

      <div className="flex flex-col gap-1.5">
        <label htmlFor={descriptionId} className="text-label font-medium text-ink">
          Mô tả (không bắt buộc)
        </label>
        <textarea
          id={descriptionId}
          rows={3}
          maxLength={4000}
          value={values.description}
          onChange={(event) => set('description', event.target.value)}
          className="w-full rounded-md border border-line bg-surface px-3 py-2 text-body text-ink"
        />
      </div>

      {assignees.isPending ? (
        <p role="status" className="text-label text-ink-muted">
          Đang tải danh sách nhân viên…
        </p>
      ) : assignees.error ? (
        <div className="flex flex-col items-start gap-2">
          <InlineAlert hint="Bạn cần danh sách này để chọn người phụ trách.">{getErrorMessage(assignees.error)}</InlineAlert>
          <Button variant="secondary" onClick={() => void assignees.refetch()}>
            Tải lại danh sách
          </Button>
        </div>
      ) : (
        <AssigneePicker
          options={pickerOptions}
          selectedIds={values.assigneeIds}
          onChange={(ids) => set('assigneeIds', ids)}
          error={errors.assignees}
          disabled={pending}
          truncated={assignees.truncated}
        />
      )}

      <div className="grid gap-4 sm:grid-cols-2">
        <SelectField
          label="Ưu tiên"
          value={values.priority}
          onChange={(event) => set('priority', event.target.value as TaskPriority)}
        >
          {TASK_PRIORITY_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </SelectField>
        {task && (
          <SelectField
            label="Trạng thái"
            value={values.status}
            onChange={(event) => set('status', event.target.value as TaskStatus)}
          >
            {ALL_TASK_STATUS_OPTIONS.map((option) => (
              <option key={option.value} value={option.value}>
                {option.label}
              </option>
            ))}
          </SelectField>
        )}
        <TextField
          label="Ngày bắt đầu (không bắt buộc)"
          type="date"
          value={values.startDate}
          onChange={(event) => set('startDate', event.target.value)}
        />
        <TextField
          label="Hạn hoàn thành (không bắt buộc)"
          type="date"
          min={values.startDate || undefined}
          value={values.dueDate}
          error={errors.dueDate}
          hint="Chỉ tính theo ngày, không có giờ."
          onChange={(event) => set('dueDate', event.target.value)}
        />
      </div>

      <ChecklistEditor items={values.checklist} onChange={(items) => set('checklist', items)} disabled={pending} />

      {requestError && (
        <InlineAlert
          hint={
            task
              ? 'Nếu một phần đã được lưu, danh sách phía dưới đã cập nhật. Bấm lưu lại để thử tiếp.'
              : 'Việc chưa được tạo. Bấm giao việc lại để thử tiếp.'
          }
        >
          {getErrorMessage(requestError)}
        </InlineAlert>
      )}

      <div className="flex flex-wrap items-center gap-2">
        <Button type="submit" loading={pending} disabled={unchanged || assignees.isPending}>
          {task ? 'Lưu thay đổi' : 'Giao việc'}
        </Button>
        <Button variant="secondary" disabled={pending} onClick={onCancel}>
          Hủy
        </Button>
        {unchanged && <span className="text-meta text-ink-muted">Chưa có thay đổi nào để lưu.</span>}
      </div>
    </form>
  )
}
