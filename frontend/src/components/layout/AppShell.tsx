import { Outlet } from 'react-router-dom'

import { Brand } from './Brand'
import { MainNav } from './MainNav'
import { UserMenu } from './UserMenu'

/**
 * Khung giao diện sau đăng nhập: header (thương hiệu + menu người dùng) luôn ở trên, bên dưới là điều hướng
 * (thanh bên trên màn hình rộng, thanh ngang trên điện thoại) và vùng nội dung.
 */
export function AppShell() {
  return (
    <div className="flex min-h-full flex-col">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-3 focus:top-3 focus:z-20 focus:rounded-md focus:bg-surface focus:px-3 focus:py-2 focus:text-label focus:font-medium focus:text-accent"
      >
        Bỏ qua tới nội dung chính
      </a>

      <header className="flex h-14 shrink-0 items-center justify-between border-b border-line bg-surface px-4 md:px-6">
        <Brand to="/" />
        <UserMenu />
      </header>

      <div className="flex flex-1 flex-col md:flex-row">
        <div className="border-b border-line bg-surface px-2 py-1.5 md:w-56 md:shrink-0 md:border-b-0 md:border-r md:px-3 md:py-4">
          <MainNav />
        </div>
        <main id="main" tabIndex={-1} className="flex-1 px-4 py-6 focus:outline-none md:px-8 md:py-8">
          <div className="mx-auto max-w-5xl">
            <Outlet />
          </div>
        </main>
      </div>
    </div>
  )
}
