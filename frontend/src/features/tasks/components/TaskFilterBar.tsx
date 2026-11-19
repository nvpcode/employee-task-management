import { FilterDisclosure } from '@/components/ui/FilterDisclosure'
import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'

import { ALL_TASK_STATUS_OPTIONS, TASK_PRIORITY_OPTIONS } from '../labels'
import type { TaskAssignee, TaskFilters, TaskPriority, TaskStatus } from '../types'

interface TaskFilterBarProps {
  filters: TaskFilters
  assignees: TaskAssignee[]
  onChange: (changes: Partial<TaskFilters>) => void
}

/**
 * Bộ lọc danh sách công việc: tìm theo tiêu đề, người phụ trách, trạng thái, ưu tiên và "chỉ việc quá hạn".
 * Ô tìm luôn hiện vì là bộ lọc dùng nhiều nhất; bốn bộ lọc còn lại thu vào nút "Bộ lọc" trên điện thoại.
 */
export function TaskFilterBar({ filters, assignees, onChange }: TaskFilterBarProps) {
  // Chỉ đếm bộ lọc nằm trong vùng thu gọn; ô tìm luôn hiện nên người dùng đã thấy nó.
  const activeCount = [filters.assigneeId !== '', filters.status !== '', filters.priority !== '', filters.overdueOnly].filter(
    Boolean,
  ).length

  return (
    <div role="search" aria-label="Bộ lọc công việc" className="mb-5 flex flex-col gap-3">
      <TextField
        label="Tìm theo tiêu đề"
        type="search"
        placeholder="Gõ một phần tiêu đề công việc"
        value={filters.q}
        onChange={(event) => onChange({ q: event.target.value })}
      />
      <FilterDisclosure activeCount={activeCount}>
        <div className="flex flex-col gap-3">
          <div className="grid gap-3 sm:grid-cols-3">
            <SelectField
              label="Người phụ trách"
              value={filters.assigneeId}
              onChange={(event) => onChange({ assigneeId: event.target.value })}
            >
              <option value="">Tất cả</option>
              {assignees.map((assignee) => (
                <option key={assignee.id} value={assignee.id}>
                  {assignee.full_name}
                </option>
              ))}
            </SelectField>
            <SelectField
              label="Trạng thái"
              value={filters.status}
              onChange={(event) => onChange({ status: event.target.value as TaskStatus | '' })}
            >
              <option value="">Tất cả</option>
              {ALL_TASK_STATUS_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </SelectField>
            <SelectField
              label="Ưu tiên"
              value={filters.priority}
              onChange={(event) => onChange({ priority: event.target.value as TaskPriority | '' })}
            >
              <option value="">Tất cả</option>
              {TASK_PRIORITY_OPTIONS.map((option) => (
                <option key={option.value} value={option.value}>
                  {option.label}
                </option>
              ))}
            </SelectField>
          </div>
          <label className="flex min-h-11 w-fit cursor-pointer items-center gap-3 text-label text-ink md:min-h-10">
            <input
              type="checkbox"
              checked={filters.overdueOnly}
              onChange={(event) => onChange({ overdueOnly: event.target.checked })}
              className="size-5 shrink-0"
            />
            Chỉ hiện việc quá hạn
          </label>
        </div>
      </FilterDisclosure>
    </div>
  )
}
