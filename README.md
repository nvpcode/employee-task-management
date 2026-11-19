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

**Phase 3 — Email nhắc tự động** (xong, đã gửi thử thật qua Gmail): Celery Beat mỗi phút lập thông báo đến giờ, Worker gửi
qua SMTP với khóa chống trùng, kiểm tra lại điều kiện lúc gửi, thử lại có backoff và giới hạn, chạy bù khi bị gián đoạn.
Xem mục "Email nhắc" bên dưới.

**Phase 4 — Dashboard và vận hành** (code đã viết và nối; đang kiểm chứng): Tổng quan và báo cáo check-in/task
(`/dashboard`), nhật ký email kèm đổi quy tắc nhắc và gửi lại thư thất bại (`/notifications`), nhật ký hệ thống và đăng nhập
(`/audit`, ADMIN), rate limit đăng nhập bằng Redis, script sao lưu/khôi phục MongoDB, mẫu cấu hình HTTPS production.

Chưa có: quên mật khẩu bằng email, xuất CSV/Excel, KPI email nhắc trên dashboard, kiểm chứng HTTPS với chứng chỉ thật.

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

## Rate limit

Đăng nhập bị giới hạn tần suất bằng Redis (cửa sổ cố định) theo **IP** và theo **email**; đổi mật khẩu theo tài khoản. Vượt ngưỡng trả
HTTP 429 mã `RATE_LIMITED` kèm header `Retry-After`. Ngưỡng chỉnh bằng `RATE_LIMIT_*` trong `.env` (xem `.env.example`).
Redis không kết nối được thì **cho qua** (fail-open) và ghi log cảnh báo, để sự cố Redis không khóa mọi người đăng nhập.
IP client lấy từ `X-Forwarded-For` do Nginx ghi đè bằng IP thật (không tin header do client gửi).

## Sao lưu và khôi phục

Chạy từ thư mục gốc dự án (Git Bash/Linux), khi `docker compose` đang chạy service `mongo`:

```bash
bash scripts/backup.sh                       # tạo backups/edtms-<db>-<thời gian>.archive.gz, giữ 14 bản mới nhất
BACKUP_KEEP=30 bash scripts/backup.sh        # đổi số bản giữ lại
bash scripts/restore.sh backups/<file>       # GHI ĐÈ dữ liệu: phải gõ lại tên database để xác nhận
bash scripts/restore.sh --yes backups/<file> # bỏ qua xác nhận (chỉ dùng khi tự động hóa)
```

- Thư mục `backups/` đã nằm trong `.gitignore`; bản sao lưu chứa dữ liệu nhân sự, hãy chép ra nơi lưu trữ khác máy chủ và hạn chế quyền truy cập.
- Chạy định kỳ bằng cron, ví dụ 02:00 mỗi đêm: `0 2 * * * cd /đường/dẫn/dự/án && bash scripts/backup.sh >> backups/backup.log 2>&1`.
- Khi restore nên dừng `backend worker beat` trước (`docker compose stop backend worker beat`), xong thì `docker compose up -d`.
- Các script **chưa được chạy thử**. Hãy thử khôi phục vào một môi trường thử trước khi dựa vào bản sao lưu (spec §11.2 yêu cầu kiểm thử restore).

## Triển khai production (HTTPS)

> Các file `docker-compose.prod.yml` và `infra/nginx/nginx.prod.conf` là **mẫu, chưa chạy thử với chứng chỉ thật**. Hãy rà soát và thử ở môi trường staging.

Kiến trúc: container `proxy` (Nginx) là cổng duy nhất ra Internet (80 → chuyển sang 443; 443 phục vụ HTTPS), chuyển `/api/` tới `backend`
và phần còn lại tới `frontend`. Backend, MongoDB, Redis không publish cổng.

1. **Tên miền:** trỏ DNS về máy chủ; thay `edtms.example.com` trong `infra/nginx/nginx.prod.conf` (hai chỗ).
2. **Chứng chỉ** đặt ở `infra/certs/fullchain.pem` và `infra/certs/privkey.pem` (thư mục không được commit):
   - *Chứng chỉ công ty:* chép hai file vào đúng tên trên.
   - *Let's Encrypt:* lần đầu chưa có chứng chỉ nên Nginx chưa khởi động được. Cách làm gợi ý: tạm dùng chứng chỉ tự ký để `proxy` chạy,
     rồi xin chứng chỉ bằng webroot, ví dụ
     `certbot certonly --webroot -w "$PWD/infra/certbot-www" -d <tên miền>`, chép `fullchain.pem`/`privkey.pem` từ
     `/etc/letsencrypt/live/<tên miền>/` vào `infra/certs/` và `docker compose ... exec proxy nginx -s reload`.
     Gia hạn (cron hằng tuần) lặp lại bước chép + reload.
3. **`.env`:** `FRONTEND_BASE_URL=https://<tên miền>` (bắt buộc, dùng cho CORS và liên kết trong email); `COOKIE_SECURE=true` và
   `EMAIL_REDIRECT_TO` rỗng đã được file prod đặt sẵn.
4. **Chạy:** `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build` (cần Compose >= 2.24), rồi
   `docker compose -f docker-compose.yml -f docker-compose.prod.yml exec backend python -m app.cli.seed`.
5. **Kiểm tra:** truy cập `http://<tên miền>` phải chuyển sang HTTPS; đăng nhập được (cookie có cờ Secure); mở console trình duyệt
   xem có báo CSP chặn tài nguyên nào không (CSP trong mẫu chưa được kiểm chứng với bản build thật).

Danh sách kiểm trước khi mở cho người dùng:

- [ ] `JWT_SECRET` mới, ngẫu nhiên >= 32 ký tự (`python -c "import secrets; print(secrets.token_urlsafe(48))"`); không dùng lại giá trị khi thử.
- [ ] SMTP: điền `SMTP_HOST/PORT/USERNAME/PASSWORD/FROM` (cổng 587 dùng STARTTLS; 465 đặt `SMTP_USE_SSL=true`, `SMTP_STARTTLS=false`),
      dùng tài khoản gửi có quyền tối thiểu hoặc app password; gửi thử với `EMAIL_REDIRECT_TO` ở staging rồi để trống ở production.
- [ ] Đổi mật khẩu ADMIN seed ngay lần đăng nhập đầu; xóa `SEED_ADMIN_PASSWORD` khỏi `.env` sau khi seed.
- [ ] Cron sao lưu MongoDB đã chạy và đã thử restore thành công; bản sao lưu được chép ra ngoài máy chủ.
- [ ] Máy chủ chỉ mở cổng 80/443 (và SSH); không mở 8000, 8080, 27017, 6379.
- [ ] Theo dõi `docker compose logs worker` (email `failed`) và log cảnh báo "Rate limit ... Redis lỗi".
- [ ] Nếu đặt sau load balancer/proxy khác của công ty: cấu hình để proxy ngoài này ghi IP thật vào `X-Forwarded-For`
      và đặt `real_ip` trong Nginx; nếu không, rate limit theo IP sẽ gom mọi người về một IP.

## Cấu trúc

Backend và frontend đều tổ chức **theo tính năng** (mỗi feature tự chứa code của nó). Xem [docs/spec.md §12](docs/spec.md)
và [CLAUDE.md](CLAUDE.md).

## Nhánh

- `production` — nhánh mặc định (trạng thái ổn định).
- Phát triển theo feature branch, PR vào `production`.
