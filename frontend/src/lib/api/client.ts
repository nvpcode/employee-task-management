import { CSRF_HEADER, readCsrfToken } from './csrf'
import { ApiError } from './errors'

const API_BASE = '/api/v1'

type Method = 'GET' | 'POST' | 'PATCH' | 'DELETE'
type QueryValue = string | number | boolean | null | undefined

interface RequestOptions {
  method?: Method
  body?: unknown
  /** Tham số query; giá trị null/undefined/chuỗi rỗng bị bỏ qua. */
  query?: Record<string, QueryValue>
  signal?: AbortSignal
}

/** Ghép `/api/v1` + đường dẫn + query string. */
function buildUrl(path: string, query?: Record<string, QueryValue>): string {
  const params = new URLSearchParams()
  for (const [key, value] of Object.entries(query ?? {})) {
    if (value !== null && value !== undefined && value !== '') params.set(key, String(value))
  }
  const qs = params.toString()
  return `${API_BASE}${path}${qs ? `?${qs}` : ''}`
}

/** Đọc JSON an toàn: thân rỗng hoặc không phải JSON trả null thay vì ném lỗi. */
async function parseJson(response: Response): Promise<unknown> {
  try {
    return await response.json()
  } catch {
    return null
  }
}

/**
 * Gọi API backend. Cookie phiên tự đi kèm (cùng origin); request đổi dữ liệu tự gắn header CSRF.
 * Ném `ApiError` khi mã HTTP không thành công.
 */
export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body, query, signal } = options

  const headers: Record<string, string> = { Accept: 'application/json' }
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET') {
    const csrfToken = readCsrfToken()
    if (csrfToken) headers[CSRF_HEADER] = csrfToken
  }

  const response = await fetch(buildUrl(path, query), {
    method,
    headers,
    credentials: 'same-origin',
    body: body === undefined ? undefined : JSON.stringify(body),
    signal,
  })

  if (response.status === 204) return undefined as T
  const payload = await parseJson(response)
  if (!response.ok) throw ApiError.fromResponse(response.status, payload)
  return payload as T
}
