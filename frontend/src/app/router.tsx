import { createBrowserRouter } from 'react-router-dom'

import { AppShell } from '@/components/layout/AppShell'
import { RequireAuth, RequireRole } from '@/features/auth'
import { AuditPage } from '@/pages/AuditPage'
import { CalendarSettingsPage } from '@/pages/CalendarSettingsPage'
import { ChangePasswordPage } from '@/pages/ChangePasswordPage'
import { DashboardPage } from '@/pages/DashboardPage'
import { ForgotPasswordPage } from '@/pages/ForgotPasswordPage'
import { HistoryPage } from '@/pages/HistoryPage'
import { ResetPasswordPage } from '@/pages/ResetPasswordPage'
import { NotificationsPage } from '@/pages/NotificationsPage'
import { TasksPage } from '@/pages/TasksPage'
import { TeamPage } from '@/pages/TeamPage'
import { TodayPage } from '@/pages/TodayPage'
import { DepartmentsPage } from '@/pages/DepartmentsPage'
import { EmployeesPage } from '@/pages/EmployeesPage'
import { LeavesPage } from '@/pages/LeavesPage'
import { LoginPage } from '@/pages/LoginPage'
import { NotFoundPage } from '@/pages/NotFoundPage'

/**
 * Bảng route của ứng dụng. Thêm trang mới: thêm route ở đây và một mục ở `components/layout/nav-items.ts`.
 * Việc ẩn/hiện theo vai trò chỉ là trải nghiệm; quyền thật do backend kiểm tra ở mọi API.
 */
export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  // Công khai: người quên mật khẩu chưa đăng nhập được nên hai trang này nằm ngoài `RequireAuth`.
  { path: '/forgot-password', element: <ForgotPasswordPage /> },
  { path: '/reset-password', element: <ResetPasswordPage /> },
  {
    element: <RequireAuth />,
    children: [
      { path: '/change-password', element: <ChangePasswordPage /> },
      {
        element: <AppShell />,
        children: [
          { path: '/', element: <TodayPage /> },
          { path: '/history', element: <HistoryPage /> },
          { path: '/leaves', element: <LeavesPage /> },
          {
            element: <RequireRole roles={['ADMIN', 'HR', 'MANAGER']} />,
            children: [
              { path: '/dashboard', element: <DashboardPage /> },
              { path: '/team', element: <TeamPage /> },
              { path: '/tasks', element: <TasksPage /> },
              { path: '/employees', element: <EmployeesPage /> },
            ],
          },
          {
            element: <RequireRole roles={['ADMIN', 'MANAGER']} />,
            children: [{ path: '/notifications', element: <NotificationsPage /> }],
          },
          {
            element: <RequireRole roles={['ADMIN']} />,
            children: [{ path: '/audit', element: <AuditPage /> }],
          },
          {
            element: <RequireRole roles={['ADMIN', 'HR']} />,
            children: [
              { path: '/departments', element: <DepartmentsPage /> },
              { path: '/settings/calendar', element: <CalendarSettingsPage /> },
            ],
          },
        ],
      },
    ],
  },
  { path: '*', element: <NotFoundPage /> },
])
