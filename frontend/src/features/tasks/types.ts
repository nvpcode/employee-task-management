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
