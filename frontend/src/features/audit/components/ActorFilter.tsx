import { useState } from 'react'

import { SelectField } from '@/components/ui/SelectField'
import { TextField } from '@/components/ui/TextField'
import { useEmployees } from '@/features/employees'
import { useDebouncedValue } from '@/lib/use-debounced-value'

interface ActorFilterProps {
  /** `employees._id` đang chọn, rỗng là tất cả. */
  value: string
  onChange: (actorId: string) => void
}

/**
 * Chọn người thực hiện: gõ để tìm trong danh sách nhân viên rồi chọn từ ô chọn. Làm vậy vì công ty có thể có hơn
 * một trang nhân viên, và máy chủ lọc theo id chứ không theo tên gõ tự do.
 */
export function ActorFilter({ value, onChange }: ActorFilterProps) {
  const [search, setSearch] = useState('')
  const [selectedName, setSelectedName] = useState('')
  const debounced = useDebouncedValue(search)
  const { data, isPending, error } = useEmployees({ q: debounced, status: '' }, { page: 1, limit: 20 })

  const items = data?.items ?? []
  const selectedMissing = value !== '' && !items.some((employee) => employee.id === value)

  return (
    <div className="grid gap-3 sm:grid-cols-2">
      <TextField
        label="Tìm người thực hiện"
        type="search"
        placeholder="Tên hoặc mã nhân viên"
        value={search}
        onChange={(event) => setSearch(event.target.value)}
        error={error ? 'Không tải được danh sách nhân viên.' : undefined}
      />
      <SelectField
        label="Người thực hiện"
        value={value}
        disabled={isPending && !data}
        onChange={(event) => {
          const id = event.target.value
          onChange(id)
          setSelectedName(items.find((employee) => employee.id === id)?.full_name ?? '')
        }}
      >
        <option value="">Tất cả</option>
        {selectedMissing && <option value={value}>{selectedName || 'Người đã chọn'}</option>}
        {items.map((employee) => (
          <option key={employee.id} value={employee.id}>
            {employee.full_name} ({employee.employee_code})
          </option>
        ))}
      </SelectField>
    </div>
  )
}
