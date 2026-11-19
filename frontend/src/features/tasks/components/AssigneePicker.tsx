import { useId, useState } from 'react'

import { TextField } from '@/components/ui/TextField'

import type { TaskAssignee } from '../types'

const SEARCH_THRESHOLD = 8

interface AssigneePickerProps {
  options: TaskAssignee[]
  selectedIds: string[]
  onChange: (ids: string[]) => void
  /** Thông báo lỗi kiểm tra (chưa chọn ai...). */
  error?: string
  /** Lưu hoặc tải dữ liệu đang chạy: khóa ô chọn. */
  disabled?: boolean
  /** Ghi chú khi danh sách nhân viên bị cắt do quá nhiều. */
  truncated?: boolean
}

/**
 * Chọn một hoặc nhiều người phụ trách bằng hộp tick. Cả dòng là vùng chạm 44px trên điện thoại. Khi danh sách dài
 * có ô tìm theo tên; người đã chọn vẫn tính dù đang bị lọc khỏi tầm nhìn.
 */
export function AssigneePicker({ options, selectedIds, onChange, error, disabled, truncated }: AssigneePickerProps) {
  const errorId = useId()
  const [search, setSearch] = useState('')
  const needle = search.trim().toLocaleLowerCase('vi')
  const visible = needle ? options.filter((option) => option.full_name.toLocaleLowerCase('vi').includes(needle)) : options

  const toggle = (id: string) => {
    onChange(selectedIds.includes(id) ? selectedIds.filter((value) => value !== id) : [...selectedIds, id])
  }

  return (
    <fieldset disabled={disabled} aria-describedby={error ? errorId : undefined} className="flex flex-col gap-2">
      <legend className="text-label font-medium text-ink">Người phụ trách</legend>
      {options.length > SEARCH_THRESHOLD && (
        <TextField
          label="Tìm người trong danh sách"
          type="search"
          value={search}
          onChange={(event) => setSearch(event.target.value)}
        />
      )}
      <ul
        className={`max-h-56 overflow-y-auto rounded-md border bg-surface ${error ? 'border-danger' : 'border-line'}`}
      >
        {visible.length === 0 ? (
          <li className="px-3 py-3 text-label text-ink-muted">Không có ai khớp tên đã nhập.</li>
        ) : (
          visible.map((option) => (
            <li key={option.id}>
              <label className="flex min-h-11 cursor-pointer items-center gap-3 px-3 text-label text-ink hover:bg-canvas md:min-h-10">
                <input
                  type="checkbox"
                  checked={selectedIds.includes(option.id)}
                  onChange={() => toggle(option.id)}
                  className="size-5 shrink-0"
                />
                {option.full_name}
              </label>
            </li>
          ))
        )}
      </ul>
      <p className="text-meta text-ink-muted" aria-live="polite">
        Đã chọn {selectedIds.length} người.
        {truncated && ' Danh sách chỉ hiện 100 người đầu tiên.'}
      </p>
      {error && (
        <p id={errorId} className="text-meta font-medium text-danger">
          {error}
        </p>
      )}
    </fieldset>
  )
}
