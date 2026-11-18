import { useEffect, useId, useRef, useState } from 'react'

import { Button } from '@/components/ui/Button'
import { ChevronDownIcon } from '@/components/ui/icons'
import { ROLE_LABELS, getInitial, useCurrentUser, useSignOut } from '@/features/auth'

/**
 * Menu người dùng ở góc phải header: tên, vai trò, email và nút Đăng xuất.
 * Đăng xuất luôn nằm ở một chỗ cố định trên mọi màn hình và kích thước (tách khỏi điều hướng vì là hành động hiếm,
 * kết thúc phiên). Dạng "disclosure" (nút + vùng mở ra), đóng bằng Escape hoặc bấm ra ngoài.
 */
export function UserMenu() {
  const me = useCurrentUser()
  const { signOut, isPending } = useSignOut()
  const [open, setOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)
  const buttonRef = useRef<HTMLButtonElement>(null)
  const panelId = useId()

  useEffect(() => {
    if (!open) return

    function handlePointerDown(event: PointerEvent) {
      if (!containerRef.current?.contains(event.target as Node)) setOpen(false)
    }
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === 'Escape') {
        setOpen(false)
        buttonRef.current?.focus() // trả focus về nút để người dùng bàn phím không bị lạc
      }
    }
    document.addEventListener('pointerdown', handlePointerDown)
    document.addEventListener('keydown', handleKeyDown)
    return () => {
      document.removeEventListener('pointerdown', handlePointerDown)
      document.removeEventListener('keydown', handleKeyDown)
    }
  }, [open])

  return (
    <div ref={containerRef} className="relative">
      <button
        ref={buttonRef}
        type="button"
        aria-expanded={open}
        aria-controls={panelId}
        onClick={() => setOpen((current) => !current)}
        className="flex h-11 items-center gap-2.5 rounded-md pl-1 pr-2 hover:bg-line-soft md:h-10"
      >
        <span className="flex size-8 items-center justify-center rounded-full bg-accent-soft text-label font-semibold text-accent-strong">
          {getInitial(me.full_name)}
        </span>
        <span className="hidden max-w-48 truncate text-label font-medium text-ink sm:block">{me.full_name}</span>
        <ChevronDownIcon className="size-4 text-ink-muted" />
        <span className="sr-only">Tài khoản của bạn</span>
      </button>

      {open && (
        <div
          id={panelId}
          className="absolute right-0 top-full z-10 mt-2 w-72 max-w-[calc(100vw-2rem)] rounded-lg border border-line bg-surface p-4 shadow-[0_10px_28px_-10px_rgba(22,48,45,0.25)]"
        >
          <p className="text-label font-semibold text-ink">{me.full_name}</p>
          <p className="text-meta text-ink-muted">{ROLE_LABELS[me.role]}</p>
          <p className="mt-0.5 break-all text-meta text-ink-muted">{me.email}</p>
          <div className="mt-4 border-t border-line pt-4">
            <Button variant="secondary" className="w-full" onClick={signOut} loading={isPending}>
              Đăng xuất
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
