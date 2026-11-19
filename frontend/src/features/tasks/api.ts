import { apiRequest } from '@/lib/api/client'
import type { Page, PageParams } from '@/types/api'

import type {
  ChecklistItemInput,
  Task,
  TaskCreateInput,
  TaskFilters,
  TaskStatus,
  TaskUpdateInput,
} from './types'

/** Danh sách task theo bộ lọc + phân trang; phạm vi dữ liệu do backend giới hạn theo vai trò. */
export function fetchTasks(filters: TaskFilters, page: PageParams, signal?: AbortSignal): Promise<Page<Task>> {
  return apiRequest<Page<Task>>('/tasks', {
    query: {
      q: filters.q.trim(),
      assignee_id: filters.assigneeId,
      status: filters.status,
      priority: filters.priority,
      // Chỉ gửi khi bật: gửi `overdue=false` sẽ không có nghĩa "tất cả" ở mọi phiên bản backend.
      overdue: filters.overdueOnly ? true : undefined,
      page: page.page,
      limit: page.limit,
    },
    signal,
  })
}

/** Tạo task cá nhân: bỏ trống `assignee_ids` nghĩa là giao cho chính mình (backend quyết định). */
export function createPersonalTask(title: string): Promise<Task> {
  return apiRequest<Task>('/tasks', { method: 'POST', body: { title } })
}

/** Tạo task đầy đủ (quản lý/HR giao cho nhóm). */
export function createTask(input: TaskCreateInput): Promise<Task> {
  return apiRequest<Task>('/tasks', { method: 'POST', body: input })
}

/** Sửa task; chỉ các trường có mặt trong `changes` mới đổi. */
export function updateTask(taskId: string, changes: TaskUpdateInput): Promise<Task> {
  return apiRequest<Task>(`/tasks/${taskId}`, { method: 'PATCH', body: changes })
}

/** Người được giao chỉ đổi được `status`; nội dung task cần quyền quản lý. */
export function updateTaskStatus(taskId: string, status: TaskStatus): Promise<Task> {
  return updateTask(taskId, { status })
}

/** Gửi lại toàn bộ checklist (API thay thế cả danh sách); người được giao chỉ được tick/bỏ tick. */
export function replaceChecklist(taskId: string, items: ChecklistItemInput[]): Promise<Task> {
  return apiRequest<Task>(`/tasks/${taskId}/checklist`, {
    method: 'PATCH',
    body: { items: items.map(({ id, title, done }) => ({ id, title, done })) },
  })
}
