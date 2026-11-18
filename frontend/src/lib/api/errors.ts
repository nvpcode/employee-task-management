import type { ApiErrorBody } from '@/types/api'

/** Lỗi trả về từ API; giữ mã HTTP và mã nghiệp vụ ổn định (`code`) để giao diện phân nhánh xử lý. */
export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly details: Record<string, unknown>

  constructor(status: number, code: string, message: string, details: Record<string, unknown> = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }

  /** Dựng lỗi từ phản hồi; nếu thân không đúng định dạng chuẩn thì dùng thông báo chung. */
  static fromResponse(status: number, payload: unknown): ApiError {
    const body = payload as Partial<ApiErrorBody> | null
    return new ApiError(
      status,
      body?.code ?? 'HTTP_ERROR',
      body?.message ?? 'Đã xảy ra lỗi, vui lòng thử lại.',
      body?.details ?? {},
    )
  }

  /** Chưa đăng nhập hoặc phiên hết hạn. */
  get isUnauthenticated(): boolean {
    return this.status === 401 && this.code === 'UNAUTHENTICATED'
  }
}

/** Lấy thông báo hiển thị cho người dùng từ một lỗi bất kỳ. */
export function getErrorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message
  return 'Không kết nối được máy chủ, vui lòng thử lại.'
}
