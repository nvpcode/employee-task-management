import { apiRequest } from '@/lib/api/client'

import type { ChecklistItem, Task, TaskStatus } from './types'

/** Tạo task cá nhân: bỏ trống `assignee_ids` nghĩa là giao cho chính mình (backend quyết định). */
export function createPersonalTask(title: string): Promise<Task> {
  return apiRequest<Task>('/tasks', { method: 'POST', body: { title } })
}

/** Người được giao chỉ đổi được `status`; nội dung task cần quyền quản lý. */
export function updateTaskStatus(taskId: string, status: TaskStatus): Promise<Task> {
  return apiRequest<Task>(`/tasks/${taskId}`, { method: 'PATCH', body: { status } })
}

/** Gửi lại toàn bộ checklist (API thay thế cả danh sách); người được giao chỉ được tick/bỏ tick. */
export function replaceChecklist(taskId: string, items: ChecklistItem[]): Promise<Task> {
  return apiRequest<Task>(`/tasks/${taskId}/checklist`, {
    method: 'PATCH',
    body: { items: items.map(({ id, title, done }) => ({ id, title, done })) },
  })
}
