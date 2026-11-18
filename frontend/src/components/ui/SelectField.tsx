import { useId, type ReactNode, type SelectHTMLAttributes } from 'react'

import { ChevronDownIcon } from './icons'

interface SelectFieldProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label: string
  children: ReactNode
}

/** Ô chọn có nhãn luôn hiện; mũi tên vẽ theo hệ thiết kế thay cho mũi tên mặc định của trình duyệt. */
export function SelectField({ label, children, className = '', ...rest }: SelectFieldProps) {
  const id = useId()

  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-label font-medium text-ink">
        {label}
      </label>
      <div className="relative">
        <select
          id={id}
          className={`h-11 w-full appearance-none rounded-md border border-line bg-surface pl-3 pr-10 text-body text-ink md:h-10 ${className}`}
          {...rest}
        >
          {children}
        </select>
        <ChevronDownIcon className="pointer-events-none absolute right-3 top-1/2 size-4 -translate-y-1/2 text-ink-muted" />
      </div>
    </div>
  )
}
