import { NavLink, Outlet, useNavigate } from 'react-router-dom'

import { Button } from '@/components/ui/Button'
import { ROLE_LABELS, useCurrentUser, useLogout } from '@/features/auth'

import { NAV_ITEMS } from './nav-items'

function navLinkClass({ isActive }: { isActive: boolean }): string {
  const base = 'whitespace-nowrap rounded-md px-3 py-2 text-sm font-medium transition-colors'
  return isActive ? `${base} bg-accent-soft text-accent-strong` : `${base} text-ink-muted hover:bg-canvas hover:text-ink`
}

/** Khung giao diện sau đăng nhập: thanh bên (màn hình rộng) hoặc thanh ngang (điện thoại) + vùng nội dung. */
export function AppShell() {
  const me = useCurrentUser()
  const navigate = useNavigate()
  const logout = useLogout()

  const items = NAV_ITEMS.filter((item) => !item.roles || item.roles.includes(me.role))

  function handleLogout() {
    logout.mutate(undefined, { onSettled: () => navigate('/login', { replace: true }) })
  }

  const nav = (
    <nav aria-label="Điều hướng chính" className="flex gap-1 md:flex-col">
      {items.map((item) => (
        <NavLink key={item.to} to={item.to} end={item.to === '/'} className={navLinkClass}>
          {item.label}
        </NavLink>
      ))}
    </nav>
  )

  return (
    <div className="flex min-h-full flex-col md:flex-row">
      <aside className="border-b border-line bg-surface md:w-60 md:shrink-0 md:border-b-0 md:border-r">
        <div className="flex items-center justify-between gap-3 px-4 py-3 md:block md:py-5">
          <span className="text-base font-semibold text-ink">EDTMS</span>
          <div className="text-right md:mt-6 md:text-left">
            <p className="text-sm font-medium text-ink">{me.full_name}</p>
            <p className="text-xs text-ink-muted">{ROLE_LABELS[me.role]}</p>
          </div>
        </div>
        <div className="overflow-x-auto px-2 pb-2 md:px-3 md:pb-4">{nav}</div>
        <div className="hidden px-3 pb-4 md:block">
          <Button variant="ghost" className="w-full justify-start" onClick={handleLogout} loading={logout.isPending}>
            Đăng xuất
          </Button>
        </div>
      </aside>

      <main className="flex-1 px-4 py-6 md:px-8 md:py-8">
        <div className="mx-auto max-w-5xl">
          <Outlet />
        </div>
        <div className="mt-8 md:hidden">
          <Button variant="secondary" onClick={handleLogout} loading={logout.isPending}>
            Đăng xuất
          </Button>
        </div>
      </main>
    </div>
  )
}
