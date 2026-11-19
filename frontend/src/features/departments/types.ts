/** Phòng ban trả từ API (khớp `DepartmentOut` ở backend). */
export interface Department {
  id: string
  code: string
  name: string
  manager_id: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

/** Bộ lọc danh sách phòng ban. */
export interface DepartmentFilters {
  q: string
}

/** Dữ liệu tạo phòng ban (khớp `DepartmentCreate`). */
export interface DepartmentCreateInput {
  code: string
  name: string
}

/** Cập nhật một phần (khớp `DepartmentUpdate`); backend không cho đổi `code`. */
export interface DepartmentUpdateInput {
  name?: string
  is_active?: boolean
}
