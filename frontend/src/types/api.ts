/** Kiểu dữ liệu chung của API backend (khớp docs/spec.md §8.2). */

/** Phản hồi danh sách có phân trang. */
export interface Page<T> {
  items: T[]
  page: number
  limit: number
  total: number
}

/** Tham số phân trang gửi lên (`?page=&limit=`). */
export interface PageParams {
  page: number
  limit: number
}

/** Thân lỗi chuẩn `{code, message, details}` backend trả khi thất bại. */
export interface ApiErrorBody {
  code: string
  message: string
  details?: Record<string, unknown>
}
