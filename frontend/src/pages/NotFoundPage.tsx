import { Link } from 'react-router-dom'

/** Trang 404 cho đường dẫn không tồn tại. */
export function NotFoundPage() {
  return (
    <main className="flex min-h-full flex-col items-center justify-center gap-3 px-4 text-center">
      <h1 className="text-xl font-semibold text-ink">Không tìm thấy trang</h1>
      <p className="text-sm text-ink-muted">Đường dẫn bạn truy cập không tồn tại.</p>
      <Link to="/" className="text-sm font-medium text-accent underline underline-offset-2">
        Về trang chủ
      </Link>
    </main>
  )
}
