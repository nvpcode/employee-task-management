import type {
  ChecklistItem,
  ChecklistItemInput,
  Task,
  TaskCreateInput,
  TaskPriority,
  TaskStatus,
  TaskUpdateInput,
} from './types'

/** Giới hạn khớp backend (`schemas.py`). */
export const MAX_CHECKLIST_ITEMS = 50
export const MAX_ASSIGNEES = 20

/** Một mục checklist đang soạn; `key` ổn định cho React vì mục mới chưa có `id` từ máy chủ. */
export interface ChecklistDraft {
  key: string
  id?: string
  title: string
  done: boolean
}

/** Giá trị đang nhập của form tạo/sửa task. Ngày là chuỗi `YYYY-MM-DD` hoặc rỗng. */
export interface TaskFormValues {
  title: string
  description: string
  assigneeIds: string[]
  priority: TaskPriority
  status: TaskStatus
  startDate: string
  dueDate: string
  checklist: ChecklistDraft[]
}

export interface TaskFormErrors {
  title?: string
  assignees?: string
  dueDate?: string
}

let draftCounter = 0

/** Khóa tạm cho mục checklist mới. Không dùng `crypto.randomUUID` vì nó chỉ có trên HTTPS/localhost, còn hệ thống chạy trong mạng nội bộ. */
export function newDraftKey(): string {
  draftCounter += 1
  return `draft-${draftCounter}`
}

export function emptyFormValues(): TaskFormValues {
  return {
    title: '',
    description: '',
    assigneeIds: [],
    priority: 'medium',
    status: 'todo',
    startDate: '',
    dueDate: '',
    checklist: [],
  }
}

export function formValuesFromTask(task: Task): TaskFormValues {
  return {
    title: task.title,
    description: task.description ?? '',
    assigneeIds: task.assignees.map((assignee) => assignee.id),
    priority: task.priority,
    status: task.status,
    startDate: task.start_date ?? '',
    dueDate: task.due_date ?? '',
    checklist: task.checklist.map((item) => ({ key: item.id, id: item.id, title: item.title, done: item.done })),
  }
}

/** Kiểm tra phía giao diện để báo lỗi sớm; luật thật do máy chủ kiểm tra lại. */
export function validateForm(values: TaskFormValues): TaskFormErrors {
  const errors: TaskFormErrors = {}
  if (values.title.trim() === '') errors.title = 'Nhập tiêu đề để mọi người biết việc này là gì.'
  if (values.assigneeIds.length === 0) errors.assignees = 'Chọn ít nhất một người phụ trách.'
  else if (values.assigneeIds.length > MAX_ASSIGNEES) errors.assignees = `Chỉ giao được tối đa ${MAX_ASSIGNEES} người cho một việc.`
  if (values.startDate !== '' && values.dueDate !== '' && values.dueDate < values.startDate) {
    errors.dueDate = 'Hạn phải cùng ngày hoặc sau ngày bắt đầu. Hãy chọn lại hạn.'
  }
  return errors
}

/** Bỏ mục trống và cắt khoảng trắng: người dùng hay để lại một dòng trống ở cuối. */
function cleanChecklist(drafts: ChecklistDraft[]): ChecklistItemInput[] {
  return drafts
    .map((draft) => ({ id: draft.id, title: draft.title.trim(), done: draft.done }))
    .filter((item) => item.title !== '')
}

function textOrNull(value: string): string | null {
  const clean = value.trim()
  return clean === '' ? null : clean
}

export function buildCreateInput(values: TaskFormValues): TaskCreateInput {
  return {
    title: values.title.trim(),
    description: textOrNull(values.description),
    assignee_ids: values.assigneeIds,
    priority: values.priority,
    start_date: values.startDate || null,
    due_date: values.dueDate || null,
    checklist: cleanChecklist(values.checklist),
  }
}

function sameIds(a: string[], b: string[]): boolean {
  const sortedB = [...b].sort()
  return a.length === b.length && [...a].sort().every((value, index) => value === sortedB[index])
}

function sameChecklist(a: ChecklistItem[], b: ChecklistItemInput[]): boolean {
  return a.length === b.length && a.every((item, i) => item.id === b[i].id && item.title === b[i].title && item.done === b[i].done)
}

/**
 * So giá trị form với task gốc, chỉ trả phần đã đổi. Chỉ gửi trường đổi vì backend phân quyền theo nội dung gửi:
 * nếu chỉ đổi trạng thái thì người chỉ có quyền tiến độ vẫn lưu được.
 */
export function buildEditDiff(task: Task, values: TaskFormValues): {
  changes: TaskUpdateInput
  checklist: ChecklistItemInput[] | null
} {
  const changes: TaskUpdateInput = {}
  const title = values.title.trim()
  if (title !== task.title) changes.title = title
  const description = textOrNull(values.description)
  if (description !== task.description) changes.description = description
  if (!sameIds(values.assigneeIds, task.assignees.map((assignee) => assignee.id))) {
    changes.assignee_ids = values.assigneeIds
  }
  if (values.priority !== task.priority) changes.priority = values.priority
  if (values.status !== task.status) changes.status = values.status
  const startDate = values.startDate || null
  if (startDate !== task.start_date) changes.start_date = startDate
  const dueDate = values.dueDate || null
  if (dueDate !== task.due_date) changes.due_date = dueDate

  const checklist = cleanChecklist(values.checklist)
  return { changes, checklist: sameChecklist(task.checklist, checklist) ? null : checklist }
}
