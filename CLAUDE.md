# EDTMS — hướng dẫn cho agent

Nguồn yêu cầu chính: `docs/spec.md`. Không tự thêm module ngoài MVP khi chưa được yêu cầu.

## Quy tắc làm việc
- **Xin phép user trước khi THỰC THI code**: `npm install/run/build`, `vite`, `pytest`, `uvicorn`, `docker compose`...
  Viết/sửa file thì tự do. Commit/push chỉ khi user yêu cầu.
- Backend Python: tuân theo skill `python-clean-code` (docstring/comment tiếng Việt có dấu) và `refactor-truy-vet`.
- Cấu trúc code: skill `code-structure` — chia theo tính năng, file nhỏ một trách nhiệm.
- UI/UX: dùng skill `impeccable` (đã cài global). Token thiết kế ở `frontend/src/styles/index.css`.

## Cấu trúc
- `backend/app/features/<feature>/`: `router.py` → `service.py` → `repository.py`, cùng `schemas.py`, `deps.py`,
  `permissions.py`, `mappers.py`, `tests/`. Thêm feature: tạo thư mục + `include_router` ở `backend/app/api/v1.py`.
- `backend/app/features/*/__init__.py` **không** import `router` (tránh import vòng với `auth.deps`).
- `backend/app/core` (cấu hình, bảo mật, lỗi, vai trò) và `backend/app/shared` (chỉ khi >= 2 feature dùng).
- `frontend/src/features/<feature>/`: `api.ts`, `hooks.ts`, `types.ts`, `components/`, `index.ts` (mặt tiền).
  Bên ngoài feature chỉ import qua `index.ts`. Trang ghép feature ở `pages/`, route ở `app/router.tsx`.

## Quyết định đã chốt (xem spec §1.4)
- Gộp `users` + `employees` thành collection `employees`; mọi tham chiếu dùng `employees._id`.
- `daily_checkins` chỉ tạo khi nhân viên xác nhận; `not_checked_in`/`exempt` là trạng thái suy ra lúc query.
- Hỗ trợ nghỉ nửa ngày (`day_part`).
- Phạm vi RBAC MVP một cấp: MANAGER chỉ thấy nhân viên có `manager_id` là mình.

## Lệnh (chỉ chạy khi được user cho phép)
- Backend test: `cd backend && pytest`
- Frontend kiểm tra kiểu: `cd frontend && npm run typecheck`
- Chạy cả hệ thống: `docker compose up --build`; tạo ADMIN: `docker compose exec backend python -m app.cli.seed_admin`
