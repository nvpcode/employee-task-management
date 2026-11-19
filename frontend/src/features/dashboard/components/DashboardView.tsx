import { useState } from 'react'

import { validateDateRange } from '@/components/ui/DateRangeFilter'
import { ErrorState, LoadingState } from '@/components/ui/StatePanels'
import { useCurrentUser } from '@/features/auth'
import { getErrorMessage } from '@/lib/api/errors'

import { useCheckinSummary, useDepartmentOptions, useTaskSummary } from '../hooks'
import { DASHBOARD_RANGE_RULES } from '../range-rules'
import type { DashboardFilters } from '../types'
import { AttentionList } from './AttentionList'
import { CheckinSection } from './CheckinSection'
import { DashboardFilterBar, defaultDashboardFilters } from './DashboardFilterBar'
import { TaskSection } from './TaskSection'

/**
 * Màn "Tổng quan" cho quản lý/HR/ADMIN (docs/spec.md §10): tổng hợp check-in theo khoảng ngày, danh sách người cần chú ý
 * và phân bổ công việc. Phạm vi do backend quyết định (quản lý chỉ thấy nhân viên trực tiếp, không gồm chính mình) nên
 * giao diện không lọc thêm; chỉ HR/ADMIN được chọn phòng ban.
 */
export function DashboardView() {
  const user = useCurrentUser()
  const canPickDepartment = user.role === 'HR' || user.role === 'ADMIN'
  const [filters, setFilters] = useState<DashboardFilters>(defaultDashboardFilters)

  const rangeError = validateDateRange(filters, DASHBOARD_RANGE_RULES)
  const checkin = useCheckinSummary(filters, rangeError === null)
  const tasks = useTaskSummary(filters.departmentId)
  const departments = useDepartmentOptions(canPickDepartment)

  return (
    <div className="flex flex-col gap-8">
      <DashboardFilterBar
        filters={filters}
        departments={canPickDepartment ? (departments.data?.items ?? []) : null}
        onChange={setFilters}
      />

      {checkin.isPending && rangeError === null ? (
        <LoadingState label="Đang tải tổng hợp check-in…" />
      ) : checkin.error && !checkin.data ? (
        <ErrorState message={getErrorMessage(checkin.error)} onRetry={() => void checkin.refetch()} />
      ) : checkin.data ? (
        <>
          {checkin.error && (
            <p role="alert" className="text-label font-medium text-danger">
              {getErrorMessage(checkin.error)} Đang hiển thị dữ liệu lần tải trước.
            </p>
          )}
          <CheckinSection data={checkin.data} />
          <AttentionList
            items={checkin.data.items}
            total={checkin.data.items_total}
            truncated={checkin.data.items_truncated}
            status={filters.status}
            summary={checkin.data.summary}
            onStatusChange={(status) => setFilters({ ...filters, status })}
          />
        </>
      ) : null}

      {tasks.isPending ? (
        <LoadingState label="Đang tải tình hình công việc…" />
      ) : tasks.error && !tasks.data ? (
        <ErrorState message={getErrorMessage(tasks.error)} onRetry={() => void tasks.refetch()} />
      ) : tasks.data ? (
        <TaskSection data={tasks.data} />
      ) : null}
    </div>
  )
}
