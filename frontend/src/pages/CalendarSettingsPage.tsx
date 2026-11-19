import { PageHeader } from '@/components/ui/PageHeader'
import { HolidaysView } from '@/features/holidays'
import { SchedulesView } from '@/features/schedules'

/** Lịch làm việc và ngày lễ công ty. Route `/settings/calendar`, chỉ ADMIN và HR (chặn bằng `RequireRole` ở `app/router.tsx`). */
export function CalendarSettingsPage() {
  return (
    <>
      <PageHeader title="Lịch & ngày lễ" description="Quy định ngày nào phải check-in và hạn check-in mỗi ngày." />
      <div className="flex flex-col gap-5">
        <SchedulesView />
        <HolidaysView />
      </div>
    </>
  )
}
