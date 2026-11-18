import { useMutation, useQueryClient } from '@tanstack/react-query'

import { createPersonalTask, replaceChecklist, updateTaskStatus } from './api'
import type { ChecklistItem, TaskStatus } from './types'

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
    mutationFn: ({ taskId, items }: { taskId: string; items: ChecklistItem[] }) => replaceChecklist(taskId, items),
    onSuccess: refresh,
  })
}
