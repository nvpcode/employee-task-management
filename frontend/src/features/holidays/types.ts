/** Ngày lễ trả từ API (khớp `HolidayOut`); `date` dạng `YYYY-MM-DD`. */
export interface Holiday {
  id: string
  date: string
  name: string
  /** MVP chỉ có `company` (toàn công ty). */
  scope: string
  created_at: string
}

export interface HolidayInput {
  date: string
  name: string
}
