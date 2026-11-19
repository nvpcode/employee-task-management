import { TextField } from '@/components/ui/TextField'

interface DateRangeFieldsProps {
  from: string
  to: string
  onChange: (range: { from: string; to: string }) => void
}

/** Hai ô ngày "Từ ngày"/"Đến ngày" (ngày nghiệp vụ, tính trọn cả ngày cuối); báo lỗi tại chỗ khi khoảng bị ngược. */
export function DateRangeFields({ from, to, onChange }: DateRangeFieldsProps) {
  const reversed = from !== '' && to !== '' && from > to
  return (
    <>
      <TextField label="Từ ngày" type="date" value={from} max={to || undefined} onChange={(e) => onChange({ from: e.target.value, to })} />
      <TextField
        label="Đến ngày"
        type="date"
        value={to}
        min={from || undefined}
        error={reversed ? 'Ngày kết thúc phải sau hoặc bằng ngày bắt đầu.' : undefined}
        onChange={(e) => onChange({ from, to: e.target.value })}
      />
    </>
  )
}
