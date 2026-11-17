# Employee & Daily Task Management System (EDTMS)

Hệ thống quản lý nhân sự, công việc và **check-in checklist hằng ngày** cho nội bộ doanh nghiệp.
Trước 09:00 mỗi ngày làm việc, nhân viên xác nhận kế hoạch công việc; hệ thống tự động gửi email
nhắc người chưa xác nhận và cung cấp dashboard/báo cáo cho HR, Manager, Admin.

> Đặc tả đầy đủ: [docs/spec.md](docs/spec.md) (v1.1).

## Stack

| Lớp | Công nghệ |
|---|---|
| Frontend | React + Vite + TypeScript, Tailwind CSS, React Router, TanStack Query |
| Backend | Python FastAPI, Pydantic v2 |
| Database | MongoDB |
| Background jobs | Celery Beat + Worker, Redis broker |
| Email | SMTP / Email API |
| Deploy | Docker Compose + Nginx |

## Cấu trúc repo (dự kiến)

```
employee-task-management/
├── frontend/        # React + Vite + TypeScript
├── backend/         # FastAPI + Celery
├── infra/nginx/
├── scripts/         # seed, backup, migration
├── docs/spec.md
├── docker-compose.yml
└── .env.example
```

## Nhánh

- `production` — nhánh mặc định (trạng thái ổn định).
- Phát triển theo feature branch, PR vào `production`.

## Trạng thái

🚧 Giai đoạn khởi tạo. Hiện mới có đặc tả (`docs/spec.md`). Mã nguồn được triển khai theo các
phase trong [§14 của spec](docs/spec.md).

## Phát triển cục bộ

Hướng dẫn chạy local/Docker, seed data, cấu hình SMTP và backup sẽ được bổ sung khi dựng Phase 1.
