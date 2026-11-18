import { NavLink } from 'react-router-dom'

import { useCurrentUser } from '@/features/auth'

import { NAV_ITEMS } from './nav-items'

function linkClass({ isActive }: { isActive: boolean }): string {
  const base = 'flex min-h-11 items-center whitespace-nowrap rounded-md px-3.5 text-label font-medium transition-colors'
  return isActive
    ? `${base} bg-accent-soft text-accent-strong`
    : `${base} text-ink-muted hover:bg-line-soft hover:text-ink`
}

/**
 * Điều hướng chính theo vai trò. Mỗi mục cao tối thiểu 44px (vùng chạm). Trên điện thoại xếp ngang và cuộn được,
 * từ màn hình `md` trở lên xếp dọc ở thanh bên.
 */
export function MainNav() {
  const me = useCurrentUser()
  const items = NAV_ITEMS.filter((item) => !item.roles || item.roles.includes(me.role))

  return (
    <nav aria-label="Điều hướng chính" className="flex gap-1 overflow-x-auto md:flex-col md:overflow-visible">
      {items.map((item) => (
        <NavLink key={item.to} to={item.to} end={item.to === '/'} className={linkClass}>
          {item.label}
        </NavLink>
      ))}
    </nav>
  )
}
