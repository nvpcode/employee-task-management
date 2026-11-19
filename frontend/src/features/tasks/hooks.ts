import { keepPreviousData, useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import type { PageParams } from '@/types/api'

import {
  createPersonalTask,
  createTask,
  fetchTasks,
  replaceChecklist,
  updateTask,
  updateTaskStatus,
} from './api'
import type { ChecklistItemInput, TaskCreateInput, TaskFilters, TaskStatus, TaskUpdateInput } from './types'

/** Danh sách task; giữ dữ liệu trang cũ trong lúc tải trang mới để danh sách không nhấp nháy. */
export function useTasks(filters: TaskFilters, page: PageParams) {
  return useQuery({
    queryKey: ['tasks', 'list', filters, page],
    queryFn: ({ signal }) => fetchTasks(filters, page, signal),
    placeholderData: keepPreviousData,
  })
}

/**
 * Sau mỗi thay đổi task, làm mới cả dữ liệu `tasks` lẫn `checkins`: màn "Hôm nay" (feature checkins) hiển thị
 * danh sách task có hiệu lực nên phải thấy thay đổi ngay. Khóa truy vấn dùng chung theo tên, không import chéo feature.
 */
function useRefreshAfterTaskChange() {
  const queryClient = useQueryClient()
  return () =>
    Promise.all([
      queryClient.invalidateQueries({ queryKey: ['tasks'] }),
      queryClient.invalidateQueries({ queryKey: ['checkins'] }),
    ])
}

export function useCreatePersonalTask() {
  const refresh = useRefreshAfterTaskChange()
  return useMutation({ mutationFn: createPersonalTask, onSuccess: refresh })
}

export function useCreateTask() {
  const refresh = useRefreshAfterTaskChange()
  return useMutation({ mutationFn: (input: TaskCreateInput) => createTask(input), onSuccess: refresh })
}

export function useUpdateTaskStatus() {
  const refresh = useRefreshAfterTaskChange()
  return useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: TaskStatus }) => updateTaskStatus(taskId, status),
    onSuccess: refresh,
  })
}

export function useReplaceChecklist() {
  const refresh = useRefreshAfterTaskChange()
  return useMutation({
    mutationFn: ({ taskId, items }: { taskId: string; items: ChecklistItemInput[] }) => replaceChecklist(taskId, items),
    onSuccess: refresh,
  })
}

interface SaveTaskEditsInput {
  taskId: string
  /** Các trường nội dung/trạng thái đã đổi; rỗng thì bỏ qua bước này. */
  changes: TaskUpdateInput
  /** Checklist mới; null nếu checklist không đổi. */
  checklist: ChecklistItemInput[] | null
}

/**
 * Lưu một lần sửa task. Backend tách nội dung (`PATCH /tasks/{id}`) và checklist (`PATCH /tasks/{id}/checklist`)
 * thành hai lời gọi nên làm tuần tự tại đây. Dù lỗi một nửa, vẫn làm mới danh sách (`onSettled`) để phần đã lưu
 * hiện ra; người dùng bấm lưu lại thì chỉ ghi đè cùng giá trị, không gây hại.
 */
export function useSaveTaskEdits() {
  const refresh = useRefreshAfterTaskChange()
  return useMutation({
    mutationFn: async ({ taskId, changes, checklist }: SaveTaskEditsInput) => {
      if (Object.keys(changes).length > 0) await updateTask(taskId, changes)
      if (checklist) await replaceChecklist(taskId, checklist)
    },
    onSettled: refresh,
  })
}
