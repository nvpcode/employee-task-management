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
| Background jobs | Celery Beat + Worker, Redis broker |
| Email | SMTP (`smtplib`), cấu hình bằng biến môi trường |
| Deploy | Docker Compose + Nginx |

## Trạng thái

**Phase 1 — Foundation** (xong): đăng nhập/đăng xuất, đổi mật khẩu, khóa tài khoản, RBAC, nhân viên, phòng ban, audit log; giao diện đăng nhập, đổi mật khẩu bắt buộc, danh sách.

**Phase 2 — Task & Check-in** (xong): lịch làm việc, ngày lễ, nghỉ phép (kể cả nửa ngày, duyệt một bước, chính sách chặt chẽ),
task + checklist con, Daily Check-in (hôm nay, xác nhận idempotent, lịch sử, trạng thái cả nhóm). Giao diện: Hôm nay,
Nhóm hôm nay, Nghỉ phép, Công việc, Lịch & ngày lễ. Trạng thái `not_checked_in`/`exempt` được **suy ra** bằng một hàm thuần
duy nhất (`backend/app/features/checkins/rules.py`).

**Phase 3 — Email nhắc tự động** (backend đã viết, đang kiểm chứng): Celery Beat mỗi phút lập thông báo đến giờ, Worker gửi
qua SMTP với khóa chống trùng, kiểm tra lại điều kiện lúc gửi, thử lại có backoff và giới hạn, chạy bù khi bị gián đoạn.
Xem mục "Email nhắc" bên dưới.

Chưa có: giao diện quản trị quy tắc nhắc và xem nhật ký email, dashboard/báo cáo (Phase 4), quên mật khẩu bằng email,
rate limit toàn cục bằng Redis.

## Chạy bằng Docker

```bash
cp .env.example .env
# Điền JWT_SECRET (>= 32 ký tự ngẫu nhiên), SEED_ADMIN_EMAIL, SEED_ADMIN_PASSWORD
docker compose up --build
docker compose exec backend python -m app.cli.seed   # tạo ADMIN và lịch làm việc mặc định (idempotent)
```

Mở http://localhost:8080 và đăng nhập bằng tài khoản ADMIN vừa tạo (bắt buộc đổi mật khẩu ở lần đầu).

## Email nhắc (Celery Worker + Beat)

`docker compose up` chạy thêm hai container `worker` (gửi email) và `beat` (mỗi phút xem quy tắc nào đến giờ). Điền `SMTP_*`
trong `.env`; để trống `SMTP_HOST` thì thông báo bị đánh dấu `failed` (hệ thống vẫn chạy bình thường).

- **Quy tắc nhắc** nằm trong collection `notification_rules`, được seed (`python -m app.cli.seed`) từ `REMINDER_*`/`ESCALATION_*`.
  Sau khi seed, DB là nguồn sự thật: seed lại không ghi đè giờ đã chỉnh.
- **Khi thử, bắt buộc đặt `EMAIL_REDIRECT_TO`** là địa chỉ của bạn: mọi email bị chuyển về đó (người nhận gốc ghi trong tiêu đề),
  không gửi cho nhân viên thật. Chỉ để trống ở production.
- **Chống gửi trùng:** khóa `idempotency_key` duy nhất theo (người nhận, ngày, quy tắc); Beat chạy lặp hay worker nhận hai lần đều an toàn.
- **Nhật ký gửi:** collection `notification_logs` (trạng thái `pending/sending/retrying/sent/cancelled/failed`, số lần thử, lỗi cuối).
  Thông báo `failed` được ghi log mức ERROR (`docker compose logs worker`).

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
