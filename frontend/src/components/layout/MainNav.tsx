import { useEffect, useRef, useState } from 'react'
import { NavLink, useLocation } from 'react-router-dom'

import { useCurrentUser } from '@/features/auth'

import { NAV_GROUPS, type NavGroup } from './nav-items'

/** Khoảng chừa ở mép khi cuộn mục đang chọn vào vùng nhìn, để mục không dính sát mép và trông như bị cắt. */
const EDGE_GAP_PX = 16

/** Nền chung của hai bóng mép: ẩn từ `md` (thanh bên dọc không cuộn ngang), không bắt chuột. */
const EDGE_FADE =
  'pointer-events-none absolute inset-y-0 w-4 transition-opacity motion-reduce:transition-none md:hidden'

function linkClass({ isActive }: { isActive: boolean }): string {
  const base = 'flex min-h-11 items-center whitespace-nowrap rounded-md px-3.5 text-label font-medium transition-colors'
  return isActive
    ? `${base} bg-accent-soft text-accent-strong`
    : `${base} text-ink-muted hover:bg-line-soft hover:text-ink`
}

/** Danh sách mục của một nhóm; có `labelledBy` thì trình đọc màn hình đọc tên nhóm trước các mục. */
function NavGroupList({ group, labelledBy }: { group: NavGroup; labelledBy?: string }) {
  return (
    <ul aria-labelledby={labelledBy} className="flex gap-1 md:flex-col">
      {group.items.map((item) => (
        <li key={item.to}>
          <NavLink to={item.to} end={item.to === '/'} className={linkClass}>
            {item.label}
          </NavLink>
        </li>
      ))}
    </ul>
  )
}

/**
 * Cuộn ngang thanh điều hướng để mục đang chọn nằm trọn trong vùng nhìn.
 *
 * Tự tính `scrollLeft` thay vì `scrollIntoView`: `scrollIntoView` có thể cuộn cả trang theo chiều dọc (khi người dùng
 * đổi trang từ một liên kết ở cuối nội dung), làm trang nhảy lên đầu ngoài ý muốn. Chỉ chạy khi thanh thật sự tràn
 * ngang (điện thoại); ở thanh bên dọc từ `md` không làm gì.
 */
function scrollActiveIntoView(nav: HTMLElement, smooth: boolean) {
  if (nav.scrollWidth <= nav.clientWidth) return
  const active = nav.querySelector<HTMLElement>('[aria-current="page"]')
  if (!active) return

  const navRect = nav.getBoundingClientRect()
  const itemRect = active.getBoundingClientRect()
  let delta = 0
  if (itemRect.left < navRect.left + EDGE_GAP_PX) delta = itemRect.left - navRect.left - EDGE_GAP_PX
  else if (itemRect.right > navRect.right - EDGE_GAP_PX) delta = itemRect.right - navRect.right + EDGE_GAP_PX
  if (delta === 0) return

  // Tôn trọng "giảm chuyển động": khi người dùng bật thì nhảy thẳng tới, không cuộn mượt.
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  nav.scrollBy({ left: delta, behavior: smooth && !reduceMotion ? 'smooth' : 'auto' })
}

/**
 * Điều hướng chính theo vai trò. Mỗi mục cao tối thiểu 44px (vùng chạm). Trên điện thoại xếp ngang và cuộn được,
 * từ màn hình `md` trở lên xếp dọc ở thanh bên.
 */
export function MainNav() {
  const me = useCurrentUser()
  // Nhóm không còn mục nào cho vai trò này thì ẩn luôn; chỉ còn một nhóm (nhân viên thường) thì bỏ hẳn nhãn nhóm.
  const groups = NAV_GROUPS.map((group) => ({
    ...group,
    items: group.items.filter((item) => !item.roles || item.roles.includes(me.role)),
  })).filter((group) => group.items.length > 0)
  const showGroupLabels = groups.length > 1
  const itemCount = groups.reduce((sum, group) => sum + group.items.length, 0)
  const navRef = useRef<HTMLElement>(null)
  const { pathname } = useLocation()
  const hasMountedRef = useRef(false)
  const [edges, setEdges] = useState({ start: false, end: false })

  /** Còn nội dung bị che ở đầu/cuối thanh không; chỉ set state khi giá trị đổi để cuộn không render thừa. */
  function updateEdges(nav: HTMLElement) {
    const start = nav.scrollLeft > 1
    const end = nav.scrollLeft + nav.clientWidth < nav.scrollWidth - 1
    setEdges((prev) => (prev.start === start && prev.end === end ? prev : { start, end }))
  }

  // Tính lại khi đổi route (cuộn tự động bên dưới) và khi khung đổi cỡ (xoay máy, đổi vai trò làm số mục đổi).
  useEffect(() => {
    const nav = navRef.current
    if (!nav) return
    updateEdges(nav)
    const observer = new ResizeObserver(() => updateEdges(nav))
    observer.observe(nav)
    return () => observer.disconnect()
  }, [itemCount, groups.length])

  // Mỗi lần đổi route, kéo mục đang chọn vào vùng nhìn: trên điện thoại mục ở cuối danh sách, hoặc mục đầu sau khi đã
  // cuộn, có thể bị cắt ở mép (critique thấy "Tổng quan" thành "Tổng quai"), khiến người dùng không biết mình đang ở đâu. Lần đầu tải trang nhảy
  // thẳng (không cuộn mượt) để không có chuyển động lúc vừa mở.
  useEffect(() => {
    const nav = navRef.current
    if (!nav) return
    scrollActiveIntoView(nav, hasMountedRef.current)
    hasMountedRef.current = true
  }, [pathname])

  return (
    <div className="relative">
      <nav
        ref={navRef}
        aria-label="Điều hướng chính"
        className="flex gap-1 overflow-x-auto md:flex-col md:overflow-visible"
        onScroll={(event) => updateEdges(event.currentTarget)}
      >
        <ul className="flex md:flex-col">
          {groups.map((group, index) => (
            <li
              key={group.label}
              // Điện thoại: vạch đứng mảnh ngăn nhóm (không có nhãn cho đỡ tốn chỗ). Từ `md`: nhóm sau cách nhóm trước bằng khoảng trắng.
              className={`shrink-0 ${index > 0 ? 'ml-2 border-l border-line pl-2 md:ml-0 md:mt-5 md:border-l-0 md:pl-0' : ''}`}
            >
              {showGroupLabels ? (
                <>
                  {/* Nhãn phân vùng: chữ thường, Meta 600, cách trên rõ hơn dưới. Trên điện thoại chỉ còn cho trình đọc màn hình. */}
                  <p id={`nav-group-${index}`} className="px-3.5 pb-1 text-meta font-semibold text-ink-muted max-md:sr-only">
                    {group.label}
                  </p>
                  <NavGroupList group={group} labelledBy={`nav-group-${index}`} />
                </>
              ) : (
                <NavGroupList group={group} />
              )}
            </li>
          ))}
        </ul>
      </nav>
      {/* Bóng mép chỉ trên điện thoại, báo "còn mục ở phía này": gradient từ token `surface` mỏng 16px, chỉ hiện ở phía còn
          nội dung để chữ mục đang đọc ở giữa không bị mờ. Không có chuyển động nào ngoài đổi độ mờ (tắt khi giảm chuyển động). */}
      <span
        aria-hidden="true"
        className={`${EDGE_FADE} left-0 bg-linear-to-r from-surface to-transparent ${edges.start ? 'opacity-100' : 'opacity-0'}`}
      />
      <span
        aria-hidden="true"
        className={`${EDGE_FADE} right-0 bg-linear-to-l from-surface to-transparent ${edges.end ? 'opacity-100' : 'opacity-0'}`}
      />
    </div>
  )
}
