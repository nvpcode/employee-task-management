import { useCurrentUser } from '@/features/auth'

import { LeaveRequestForm } from './LeaveRequestForm'
import { MyLeaves } from './MyLeaves'
import { PendingApprovals } from './PendingApprovals'

/** Màn "Nghỉ phép": mọi người xin nghỉ và xem đơn của mình; quản lý/HR/ADMIN có thêm danh sách chờ duyệt (đặt lên đầu). */
export function LeavesView() {
  const me = useCurrentUser()
  const canApprove = me.role === 'MANAGER' || me.role === 'HR' || me.role === 'ADMIN'

  return (
    <div className="flex flex-col gap-5">
      {canApprove && <PendingApprovals myId={me.id} />}
      <LeaveRequestForm />
      <MyLeaves employeeId={me.id} />
    </div>
  )
}
