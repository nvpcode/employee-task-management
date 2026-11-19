export type TaskStatus = 'todo' | 'in_progress' | 'blocked' | 'done' | 'cancelled'
export type TaskPriority = 'low' | 'medium' | 'high' | 'urgent'

export interface ChecklistItem {
  id: string
  title: string
  done: boolean
}

export interface TaskAssignee {
  id: string
  full_name: string
}

/** Task trả từ API (khớp `TaskOut` ở backend); ngày dạng `YYYY-MM-DD`. */
export interface Task {
  id: string
  title: string
  description: string | null
  creator_id: string
  creator_name: string | null
  assignees: TaskAssignee[]
  department_id: string | null
  priority: TaskPriority
  status: TaskStatus
  start_date: string | null
  due_date: string | null
  is_overdue: boolean
  labels: string[]
  checklist: ChecklistItem[]
  created_at: string
  updated_at: string
}

/** Bộ lọc danh sách task ở màn "Công việc". Chuỗi rỗng nghĩa là không lọc. */
export interface TaskFilters {
  q: string
  assigneeId: string
  status: TaskStatus | ''
  priority: TaskPriority | ''
  /** true: chỉ việc còn phải làm và đã quá hạn. */
  overdueOnly: boolean
}

/** Mục checklist gửi lên; `id` bỏ trống là mục mới (máy chủ tự sinh id). */
export interface ChecklistItemInput {
  id?: string
  title: string
  done: boolean
}

/** Nội dung tạo task (khớp `TaskCreate` ở backend). Hạn và ngày bắt đầu là NGÀY `YYYY-MM-DD`, không có giờ. */
export interface TaskCreateInput {
  title: string
  description: string | null
  assignee_ids: string[]
  priority: TaskPriority
  start_date: string | null
  due_date: string | null
  checklist: ChecklistItemInput[]
}

/** Các trường sửa được (khớp `TaskUpdate`); chỉ gửi trường nào thật sự đổi để người chỉ có quyền tiến độ vẫn đổi được trạng thái. */
export interface TaskUpdateInput {
  title?: string
  description?: string | null
  assignee_ids?: string[]
  priority?: TaskPriority
  status?: TaskStatus
  start_date?: string | null
  due_date?: string | null
}
