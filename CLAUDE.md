# EDTMS — hướng dẫn cho agent

Nguồn yêu cầu chính: `docs/spec.md`. Không tự thêm module ngoài MVP khi chưa được yêu cầu.

## Quy tắc làm việc
- **Xin phép user trước khi THỰC THI code**: `npm install/run/build`, `vite`, `pytest`, `uvicorn`, `docker compose`...
  Viết/sửa file thì tự do. Commit/push chỉ khi user yêu cầu.
- Backend Python: tuân theo skill `python-clean-code` (docstring/comment tiếng Việt có dấu) và `refactor-truy-vet`.
- Cấu trúc code: skill `code-structure` — chia theo tính năng, file nhỏ một trách nhiệm.
- UI/UX: dùng skill `impeccable` (đã cài global). Ngữ cảnh sản phẩm ở `PRODUCT.md`; hệ thiết kế ở `DESIGN.md`
  (kèm `.impeccable/design.json`: sắc độ, đoạn HTML/CSS mẫu); token thực thi (màu, vai trò chữ) ở
  `frontend/src/styles/index.css`. Đổi token thì cập nhật `DESIGN.md` (chạy lại `/impeccable document`).
  Quy ước giao diện đã chốt:
  - Tông điềm tĩnh, đáng tin; phông Be Vietnam Pro đóng gói sẵn (`styles/fonts.css`), không gọi Google Fonts.
  - Mọi cặp chữ/nền đạt WCAG AA; kiểm tra bằng số khi đổi màu. Trạng thái luôn có biểu tượng + chữ + màu
    (`components/ui/StatusLabel.tsx`), màu không bao giờ là kênh duy nhất.
  - Vùng chạm tối thiểu 44px trên điện thoại. Bảng dữ liệu có bản hàng xếp chồng cho màn hình hẹp (`*Rows.tsx`).
  - Đăng xuất chỉ ở `UserMenu` (header); không thêm nút Đăng xuất ở nơi khác trừ màn đổi mật khẩu bắt buộc.
  - Tên "EDTMS" và dấu hiệu `Brand.tsx` chỉ là tạm thời, thay khi công ty chốt thương hiệu.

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
  Màn theo dõi nhóm (Tổng quan, Nhóm hôm nay, báo cáo) không gồm chính quản lý: dùng `team_employee_ids`, không dùng `visible_employee_ids`.

## Lệnh (chỉ chạy khi được user cho phép)
- Backend test: `cd backend && pytest`
- Frontend kiểm tra kiểu: `cd frontend && npm run typecheck`
- Chạy cả hệ thống: `docker compose up --build`; tạo ADMIN: `docker compose exec backend python -m app.cli.seed`
