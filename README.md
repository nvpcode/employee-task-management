# Employee & Daily Task Management System (EDTMS)

Hệ thống quản lý nhân sự, công việc và **check-in checklist hằng ngày** cho nội bộ doanh nghiệp.
Trước 09:00 mỗi ngày làm việc, nhân viên xác nhận kế hoạch công việc; hệ thống tự động gửi email
nhắc người chưa xác nhận và cung cấp dashboard/báo cáo cho HR, Manager, Admin.

> Đặc tả đầy đủ: [docs/spec.md](docs/spec.md) (v1.2).

## Stack

| Lớp | Công nghệ |
|---|---|
| Frontend | React + Vite + TypeScript, Tailwind CSS v4, React Router, TanStack Query |
| Backend | Python FastAPI, Pydantic v2, PyMongo (async) |
| Database | MongoDB |
| Background jobs | Celery Beat + Worker, Redis broker (Phase 3) |
| Email | SMTP / Email API (Phase 3) |
| Deploy | Docker Compose + Nginx |

## Trạng thái

**Phase 1 — Foundation** (đã viết code, chưa chạy thử): đăng nhập/đăng xuất, đổi mật khẩu, khóa tài khoản khi sai nhiều
lần, phân quyền RBAC, danh sách + tạo/sửa nhân viên và phòng ban (API), audit log, giao diện đăng nhập + danh sách.

Chưa có: form tạo/sửa nhân viên/phòng ban trên giao diện, Daily Check-in, task, email nhắc (Phase 2–3), quên mật khẩu
bằng email, rate limit toàn cục bằng Redis.

## Chạy bằng Docker

```bash
cp .env.example .env
# Điền JWT_SECRET (>= 32 ký tự ngẫu nhiên), SEED_ADMIN_EMAIL, SEED_ADMIN_PASSWORD
docker compose up --build
docker compose exec backend python -m app.cli.seed_admin   # tạo ADMIN đầu tiên (idempotent)
```

Mở http://localhost:8080 và đăng nhập bằng tài khoản ADMIN vừa tạo (bắt buộc đổi mật khẩu ở lần đầu).

## Chạy khi phát triển

```bash
# Backend (cần MongoDB đang chạy; đặt MONGODB_URI=mongodb://localhost:27017 trong backend/.env)
cd backend
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000

# Frontend (Vite tự chuyển tiếp /api sang http://localhost:8000)
cd frontend
npm install
npm run dev          # http://localhost:5173
```

## Kiểm thử

```bash
cd backend && pytest            # test nằm cạnh code trong từng feature (app/**/tests/)
cd frontend && npm run typecheck
```

## Cấu trúc

Backend và frontend đều tổ chức **theo tính năng** (mỗi feature tự chứa code của nó). Xem [docs/spec.md §12](docs/spec.md)
và [CLAUDE.md](CLAUDE.md).

## Nhánh

- `production` — nhánh mặc định (trạng thái ổn định).
- Phát triển theo feature branch, PR vào `production`.
