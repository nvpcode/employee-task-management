import type { Role } from '@/features/auth'

/** Thứ tự vai trò trong ô chọn: từ quyền thấp đến cao. */
const ALL_ROLES: readonly Role[] = ['EMPLOYEE', 'MANAGER', 'HR', 'ADMIN']

/**
 * Phản chiếu `can_assign_role` ở backend: ADMIN cấp mọi vai trò, HR chỉ cấp EMPLOYEE/MANAGER.
 * Chỉ để ẩn lựa chọn vô ích; backend vẫn là nơi quyết định.
 */
export function assignableRoles(actorRole: Role): Role[] {
  if (actorRole === 'ADMIN') return [...ALL_ROLES]
  if (actorRole === 'HR') return ['EMPLOYEE', 'MANAGER']
  return []
}

/** Phản chiếu `can_modify_account`: HR không được sửa tài khoản ADMIN. */
export function canModifyAccount(actorRole: Role, targetRole: Role): boolean {
  if (actorRole === 'ADMIN') return true
  return actorRole === 'HR' && targetRole !== 'ADMIN'
}

/** Chỉ HR/ADMIN quản lý hồ sơ; MANAGER chỉ xem danh sách. */
export function canManageEmployees(role: Role): boolean {
  return role === 'ADMIN' || role === 'HR'
}
