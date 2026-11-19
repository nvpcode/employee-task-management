# SPEC — HỆ THỐNG QUẢN LÝ NHÂN SỰ & DAILY TASK CHECK-IN

> **Tên dự án (tạm thời):** Employee & Daily Task Management System (EDTMS)  
> **Phiên bản:** 1.2 — 17/11/2026 (v1.2: đồng bộ với code Phase 1 — cấu trúc feature-based, mã lỗi bổ sung)  
> **Ngôn ngữ giao diện:** Tiếng Việt (thiết kế sẵn khả năng đa ngôn ngữ)  
> **Phạm vi:** Website sử dụng nội bộ doanh nghiệp  
> **Múi giờ nghiệp vụ mặc định:** `Asia/Ho_Chi_Minh`  
> **Stack dự kiến:** React + Vite + TypeScript + FastAPI + MongoDB + Redis + Celery + SMTP/Email API

## 1. Mục tiêu và phạm vi

Xây dựng website để quản lý nhân viên, phòng ban, công việc và checklist hằng ngày. Trước 09:00 của **ngày làm việc**, nhân viên cần đăng nhập, xem công việc được giao và **xác nhận checklist/kế hoạch công việc**. Hệ thống tự động kiểm tra và gửi email nhắc nhở nếu nhân viên chưa xác nhận đúng hạn. Quản lý và HR theo dõi được tiến độ, tỷ lệ xác nhận, nhiệm vụ trễ hạn và lịch sử nhắc nhở.

### 1.1. Mục tiêu
- Quản lý tập trung hồ sơ nhân viên, phòng ban, vai trò và lịch làm việc.
- Giao việc, theo dõi nhiệm vụ và checklist chi tiết.
- Ghi nhận thời điểm nhân viên xác nhận danh sách công việc trong ngày.
- Tự động gửi email nhắc nhở, không phụ thuộc người dùng đang mở website.
- Cung cấp dashboard và báo cáo có lọc theo nhân viên, nhóm, phòng ban, thời gian.
- Đảm bảo bảo mật, lưu vết và khả năng triển khai bằng Docker.

### 1.2. Phạm vi MVP (giai đoạn 1)
1. Đăng nhập/đăng xuất, quản lý người dùng và phân quyền.
2. Quản lý nhân viên, phòng ban, trưởng nhóm/người quản lý trực tiếp.
3. Quản lý task: tạo, phân công, chỉnh sửa, deadline, trạng thái, checklist con.
4. Trang **Daily Check-in**: xem task và nhấn **Xác nhận kế hoạch hôm nay**.
5. Lịch làm việc cơ bản, ngày nghỉ công ty và ngày nghỉ phép đã được duyệt.
6. Tác vụ định kỳ kiểm tra sau 09:00 và gửi email nhắc người chưa xác nhận.
7. Lưu lịch sử email, trạng thái gửi, sự kiện check-in và nhật ký thao tác.
8. Dashboard cơ bản và danh sách nhân viên chưa check-in.

### 1.3. Ngoài phạm vi MVP
- Chấm công bằng GPS, camera, vân tay hoặc định vị thiết bị.
- Tính lương, thuế, bảo hiểm, hợp đồng lao động điện tử.
- Đánh giá KPI tự động/AI, mobile app native.
- Tích hợp HRM, SSO, Microsoft Teams/Slack/Zalo (có thể phát triển sau).

### 1.4. Các quyết định đã chốt (v1.1)
- **Mô hình tài khoản:** gộp tài khoản đăng nhập và hồ sơ nhân viên vào **một collection `employees`** (mỗi nhân viên là một tài khoản). Giảm join/đồng bộ cho MVP; xem [§7.1](#71-collections).
- **Tạo bản ghi check-in:** `daily_checkins` **chỉ được tạo khi nhân viên bấm Xác nhận** (chỉ chứa `on_time`/`late`). `not_checked_in` và `exempt` là **trạng thái suy ra lúc truy vấn**, không phải document lưu sẵn; xem [§3.5](#35-daily-check-in) và [§7.4](#74-nguyên-tắc-dữ-liệu).
- **Nghỉ nửa ngày:** MVP **hỗ trợ nghỉ nửa ngày**. Nghỉ buổi sáng (bao trùm thời điểm deadline 09:00) ⇒ `exempt`; nghỉ buổi chiều ⇒ vẫn phải check-in; xem [§3.6](#36-lịch-làm-việc-và-nghỉ-phép).

- **Hạn và ngày bắt đầu của task là NGÀY nghiệp vụ** (`start_date`, `due_date` dạng `YYYY-MM-DD`), không kèm giờ: Daily Check-in chỉ cần biết task nào còn hiệu lực trong ngày. Hạn theo giờ nằm ngoài MVP.
- **Task "có hiệu lực" trong ngày D** (đưa vào Daily Check-in và snapshot): được giao cho nhân viên, còn phải làm (`todo`/`in_progress`/`blocked`) và đã tới ngày bắt đầu (nếu có). Task quá hạn mà chưa xong vẫn hiện, đánh dấu quá hạn.
- **Duyệt nghỉ phép một bước:** do quản lý trực tiếp hoặc HR/ADMIN duyệt; không ai tự duyệt đơn của chính mình. Chỉ đơn **đã duyệt** mới làm nhân viên được miễn check-in.
- **Bản ghi check-in thắng miễn trừ:** nhân viên đã xác nhận rồi mới được duyệt phép (hoặc bị khóa tài khoản) vẫn giữ trạng thái `on_time`/`late` của bản ghi đã có.

### 1.5. Các quyết định tạm thời cần được chốt với doanh nghiệp
- **Tiêu chí đúng giờ mặc định:** nhân viên đã xác nhận checklist (không chỉ đăng nhập) trước hoặc bằng 09:00. Có thể cấu hình chế độ chỉ kiểm tra đăng nhập.
- **Thời điểm tác vụ chạy:** 09:05 để có khoảng đệm xử lý; cấu hình được 09:00 nếu công ty muốn nhắc ngay. Deadline check-in vẫn là 09:00.
- **Nhắc lần hai:** 09:30 nếu tiếp tục chưa xác nhận; chỉ gửi một lần cho mỗi mức nhắc/ngày.
- **Escalation:** thông báo Manager lúc 10:00 nếu vẫn chưa check-in (tắt mặc định ở MVP, bật qua cài đặt).
- **Ngày áp dụng:** ngày làm việc theo lịch của từng nhân viên; loại trừ ngày nghỉ lễ và nghỉ phép đã duyệt.
- **Thời gian trễ:** check-in sau 09:00 vẫn được ghi nhận, nhưng đánh dấu `late`.
- **Tần suất:** một lần xác nhận mỗi nhân viên/mỗi ngày làm việc trong MVP; mở rộng `shift_id` khi có nhiều ca/ngày.

## 2. Nhóm người dùng và quyền

| Vai trò | Quyền chính |
|---|---|
| `ADMIN` | Cấu hình hệ thống, người dùng, phân quyền, email và toàn bộ dữ liệu |
| `HR` | Quản lý hồ sơ nhân viên, lịch làm/nghỉ, xem báo cáo nhân sự |
| `MANAGER` | Quản lý task của nhóm, xem check-in nhóm và báo cáo nhóm (nhóm = nhân viên trực tiếp, không gồm chính quản lý; trạng thái của mình xem ở màn Hôm nay) |
| `EMPLOYEE` | Xem/sửa task được cấp quyền, thực hiện check-in, xem lịch sử cá nhân |

**Quy tắc:** API luôn kiểm tra quyền tại backend (RBAC + phạm vi phòng ban/nhóm). Ẩn nút trên frontend không thay thế kiểm tra quyền. Tài khoản không còn hoạt động không được đăng nhập hoặc nhận email nhắc mới.

## 3. Các phân hệ chức năng

### 3.1. Tài khoản và xác thực
- Đăng nhập bằng email công ty + mật khẩu; có thể bổ sung SSO sau.
- Hash mật khẩu bằng Argon2id; không lưu mật khẩu dạng rõ.
- Phiên đăng nhập bằng cookie `HttpOnly`, `Secure`, `SameSite` phù hợp; bảo vệ CSRF nếu dùng cookie để xác thực tác vụ thay đổi dữ liệu.
- Đăng xuất, đổi mật khẩu, quên mật khẩu bằng token hết hạn.
- Khóa/vô hiệu hóa tài khoản khi nhân viên nghỉ việc; ghi lịch sử đăng nhập.
- Giới hạn số lần đăng nhập sai (mặc định **5 lần/15 phút/tài khoản+IP** ⇒ khóa tạm 15 phút), rate limiting toàn cục.
- **Chính sách mật khẩu:** tối thiểu 10 ký tự, có chữ và số; không nằm trong danh sách mật khẩu phổ biến.
- **Khởi tạo tài khoản:** ADMIN/HR tạo nhân viên với mật khẩu tạm (hoặc gửi link mời qua email), nhân viên **bắt buộc đổi mật khẩu lần đăng nhập đầu** (cờ `must_change_password`). Token mời/reset hết hạn sau 24 giờ, dùng một lần.

### 3.2. Quản lý nhân viên
- Thêm/sửa/vô hiệu hóa nhân viên, mã nhân viên duy nhất.
- Thông tin tối thiểu: mã, họ tên, email, phòng ban, chức vụ, quản lý trực tiếp, trạng thái, ngày vào làm, lịch làm việc.
- Tìm kiếm/lọc theo phòng ban, trạng thái, người quản lý.
- Không xóa cứng hồ sơ có liên quan đến task/check-in; vô hiệu hóa bằng `status = inactive` (một nguồn sự thật duy nhất, không lưu thêm cờ `is_active` trùng lặp trên nhân viên).

### 3.3. Quản lý phòng ban
- CRUD phòng ban; thiết lập người quản lý và danh sách nhân viên.
- Không cho phép xóa phòng ban khi còn nhân viên đang hoạt động; hỗ trợ lưu trữ/ẩn.

### 3.4. Quản lý task
- Task gồm: tiêu đề, mô tả, người tạo, người phụ trách, phòng ban, mức ưu tiên, trạng thái, thời hạn, ngày bắt đầu, nhãn và checklist con.
- Trạng thái: `todo`, `in_progress`, `blocked`, `done`, `cancelled`.
- Ưu tiên: `low`, `medium`, `high`, `urgent`.
- Giao lại, bình luận, cập nhật tiến độ, kiểm tra deadline (giai đoạn 2 nếu chưa triển khai MVP).
- Task dùng cho Daily Check-in là các task có hiệu lực trong ngày; có thể bổ sung task cá nhân được tạo trong ngày.
- Chỉ người có quyền mới được tạo/giao/sửa task của người khác.

### 3.5. Daily Check-in
- Trang hôm nay hiển thị ngày/giờ địa phương, deadline xác nhận, các task đang có hiệu lực, checklist con và ghi chú kế hoạch (tùy chọn).
- Nút **Xác nhận kế hoạch hôm nay** gửi yêu cầu lên server; server xác thực người dùng và tính ngày theo múi giờ nghiệp vụ.
- Phân biệt rõ 4 trạng thái. **Chỉ `on_time` và `late` được lưu thành document** trong `daily_checkins`; `not_checked_in` và `exempt` được **tính lúc truy vấn** từ nghĩa vụ check-in + lịch nghỉ, không có document:
  - `not_checked_in`: có nghĩa vụ nhưng chưa xác nhận (không có document);
  - `on_time`: xác nhận trước hoặc đúng deadline (document, lưu `confirmed_at`);
  - `late`: xác nhận sau deadline (document, lưu `confirmed_at`);
  - `exempt`: không yêu cầu check-in do nghỉ (kể cả nghỉ sáng), ngày nghỉ, không có ca làm hoặc tài khoản inactive (không có document).
- **Hàm chuẩn `resolve_checkin_status(employee, business_date)`** dùng chung cho API `today`, report và job nhắc, để mọi nơi suy ra trạng thái theo cùng một quy tắc.
- Ghi `confirmed_at` dạng UTC, `business_date` dạng `YYYY-MM-DD`, `timezone`, `deadline_at` dạng UTC.
- Mỗi nhân viên chỉ có một bản ghi xác nhận/ngày/ca; yêu cầu lặp trả về kết quả đã tồn tại (idempotent).
- Việc xác nhận không tự động đánh dấu toàn bộ task là hoàn thành.
- Màn theo dõi nhóm (Nhóm hôm nay, tổng hợp check-in) của MANAGER chỉ gồm nhân viên trực tiếp, không gồm chính quản lý; quản lý xem trạng thái của mình ở màn Hôm nay.
- Lịch sử check-in thể hiện ngày, giờ xác nhận, trạng thái đúng/trễ và checklist snapshot.

### 3.6. Lịch làm việc và nghỉ phép
- Thiết lập lịch chuẩn thứ Hai–thứ Sáu và giờ check-in mặc định theo công ty.
- Cho phép override theo nhân viên/nhóm, ngày lễ và ngày nghỉ được duyệt.
- **Nghỉ nửa ngày:** `leave_requests` có trường `day_part` (`full` | `morning` | `afternoon`). Nghỉ phủ thời điểm deadline 09:00 (`full` hoặc `morning`) ⇒ `exempt`; nghỉ `afternoon` ⇒ vẫn phải check-in buổi sáng như thường.
- **Quy tắc gửi đơn** (kiểm tra ở backend, `features/leaves/policy.py`; đổi giá trị qua biến môi trường):
  - Không xin nghỉ cho ngày đã qua, trừ **nghỉ ốm** được xin bù tối đa `LEAVE_SICK_BACKDATE_DAYS` (mặc định 3) ngày. HR/ADMIN tạo hộ được ngày cũ, việc này ghi `backdated` vào nhật ký. Lý do: đơn duyệt cho ngày đã qua sẽ biến "chưa xác nhận" cũ thành "miễn trừ", làm sai báo cáo.
  - Khoảng nghỉ phải có ít nhất một **ngày làm việc** (theo lịch của nhân viên, trừ ngày lễ công ty); toàn ngày nghỉ hằng tuần/ngày lễ bị từ chối. Một đơn tối đa 366 ngày (chặn đầu vào vô lý, chưa phải chính sách công ty).
  - `GET /leaves/preview` trả số ngày làm việc thực sự bị trừ (nghỉ nửa ngày = 0,5) và các ngày bị bỏ qua, để form hiển thị trước khi gửi.
  - Hai đơn gửi gần như cùng lúc (bấm đúp) không cùng tồn tại: sau khi ghi, đơn kiểm tra lại và đơn có `_id` lớn hơn tự rút lại báo `LEAVE_CONFLICT`.
- **Quy tắc duyệt/hủy:**
  - **Từ chối bắt buộc có lý do** (`note`); duyệt thì không bắt buộc.
  - Chủ đơn hủy đơn chờ duyệt bất cứ lúc nào; hủy đơn **đã duyệt** chỉ được **trước ngày bắt đầu nghỉ**. Từ ngày bắt đầu trở đi chỉ HR/ADMIN hủy và **phải ghi lý do** (`cancel_note`, lưu cùng `cancelled_by`, `cancelled_at`).
  - Đơn chờ duyệt mà toàn bộ ngày nghỉ đã qua trả `is_past = true`; giao diện cảnh báo và xếp lên đầu danh sách chờ duyệt. Đơn đã xử lý hiển thị người duyệt/hủy và thời điểm.
- Khi chạy nhắc, chỉ xét nhân viên có nghĩa vụ check-in vào `business_date` tương ứng (đã trừ nghỉ phủ deadline).
- Trường hợp duyệt phép sau khi đã gửi email: không xóa lịch sử email đã gửi; hiển thị lý do miễn trừ khi báo cáo.

### 3.7. Email tự động
- Admin cấu hình deadline, thời điểm nhắc 1/2, escalation, người nhận CC (nếu cần), bật/tắt từng quy tắc.
- Mẫu email gồm: họ tên, ngày, thời hạn, link đến `/daily-checkin`, trạng thái hiện tại; không đưa dữ liệu nhân sự nhạy cảm vào email.
- Hệ thống kiểm tra vào 09:05; chỉ tạo email nếu nhân viên **chưa check-in** và không được miễn trừ.
- Nếu nhân viên đã check-in trễ nhưng trước khi worker gửi, worker phải kiểm tra lại và **hủy email chưa gửi**.
- Ghi nhận `queued`, `sending`, `sent`, `failed`, `cancelled`; lưu số lần thử, lỗi, ID từ nhà cung cấp.
- Retry với backoff cho lỗi tạm thời; không retry vô hạn, có trang xem và retry thủ công cho Admin.
- Dùng unique idempotency key theo `(employee_id, business_date, rule_id, reminder_level)` nhằm chống gửi trùng khi scheduler/worker chạy lại.
- Một email đã được nhà cung cấp chấp nhận nhưng phản hồi bị thất lạc có nguy cơ gửi lại; tích hợp provider hỗ trợ idempotency nếu có, hoặc đưa trạng thái không chắc chắn vào kiểm tra thủ công.
- Không xem đăng nhập là bằng chứng đã hoàn thành checklist, trừ khi cấu hình chuyển `trigger_basis=login`.

## 4. Quy trình nghiệp vụ

### 4.1. Luồng nhân viên
1. Nhân viên đăng nhập website.
2. Vào **Công việc hôm nay** để xem danh sách task và checklist.
3. Cập nhật kế hoạch/ghi chú cần thiết, nhấn **Xác nhận**.
4. Backend ghi thời gian xác nhận và trạng thái đúng giờ/trễ.
5. Nhân viên có thể quay lại để cập nhật task; trạng thái check-in trong ngày vẫn được bảo toàn.

### 4.2. Luồng nhắc tự động
```mermaid
flowchart TD
    A[Celery Beat kích hoạt theo lịch] --> B[Tính ngày nghiệp vụ và đối tượng phải check-in]
    B --> C[Loại trừ nghỉ phép, ngày nghỉ, nhân viên inactive]
    C --> D{Đã check-in?}
    D -- Có --> E[Không gửi]
    D -- Chưa --> F[Tạo notification với khóa chống trùng]
    F --> G[Đưa vào hàng đợi]
    G --> H[Worker kiểm tra lại điều kiện]
    H --> I{Còn cần nhắc?}
    I -- Không --> J[Hủy gửi và ghi log]
    I -- Có --> K[Gửi email qua SMTP/API]
    K --> L{Kết quả?}
    L -- Thành công --> M[Ghi sent + provider_message_id]
    L -- Lỗi tạm thời --> N[Retry có backoff, giới hạn số lần]
    L -- Lỗi vĩnh viễn/hết retry --> O[Đánh dấu failed + cảnh báo Admin]
```

### 4.3. Ví dụ
- 08:45: Nhân viên A xác nhận ⇒ `on_time`, không gửi email.
- 09:05: B chưa xác nhận ⇒ tạo và gửi nhắc 1.
- 09:10: B xác nhận ⇒ `late`, 09:30 không gửi nhắc 2.
- 09:30: C vẫn chưa xác nhận ⇒ gửi nhắc 2 nếu cấu hình bật.
- D có nghỉ phép đã duyệt ⇒ `exempt`, không gửi.

## 5. Màn hình dự kiến

| Màn hình | Vai trò | Nội dung |
|---|---|---|
| `/login` | Tất cả | Đăng nhập/khôi phục mật khẩu |
| `/dashboard` | Theo quyền | Thống kê tổng quan và cảnh báo |
| `/daily-checkin` | Employee | Task hôm nay, xác nhận, giờ xác nhận |
| `/my-tasks` | Employee | Task của tôi, trạng thái, deadline |
| `/tasks` | Manager/Admin | Danh sách, lọc, tạo/giao task |
| `/employees` | HR/Admin | Danh sách và hồ sơ nhân viên |
| `/departments` | HR/Admin | Phòng ban, quản lý |
| `/attendance-checkins` | HR/Manager/Admin | Lịch sử check-in, đúng giờ/trễ/chưa |
| `/notifications` | Manager/Admin | Nhật ký email và lỗi gửi |
| `/settings/reminders` | Admin | Quy tắc deadline và lịch nhắc |
| `/settings/calendar` | HR/Admin | Ngày làm việc, ngày lễ, nghỉ phép |

**UX:** responsive cho desktop/mobile; trạng thái check-in được nhấn mạnh; nút xác nhận rõ ràng; dashboard cho phép lọc theo phòng ban/ngày; giờ hiển thị theo múi giờ công ty; có loading/empty/error states và thông báo hành động thành công/thất bại.

## 6. Kiến trúc kỹ thuật

```text
Browser (React + Vite + TypeScript + Tailwind CSS)
    │ HTTPS
    ▼
Nginx / Reverse Proxy
    │
    ▼
FastAPI (REST API, RBAC, business rules)
    ├── MongoDB (dữ liệu nghiệp vụ + audit + notification log)
    └── Redis (Celery broker, cache nếu cần)
                ▲
Celery Beat ─────┤ lịch kiểm tra
                ▼
           Celery Worker ─────► SMTP / Email Provider
```

### 6.1. Thành phần
- **Frontend:** React + Vite (SPA), TypeScript, Tailwind CSS; routing bằng React Router; data-fetching bằng TanStack Query; thư viện UI có thể chọn shadcn/ui. Build tĩnh phục vụ qua Nginx.
- **Backend:** Python FastAPI, Pydantic v2, PyMongo Async (hoặc driver async được MongoDB hỗ trợ tại thời điểm phát triển).
- **Database:** MongoDB; collection, schema validation, index và migration script có version.
- **Background jobs:** Celery Beat + Celery Worker; Redis làm broker.
- **Email:** SMTP công ty hoặc Gmail API/Microsoft Graph tùy hạ tầng; bí mật lưu trong biến môi trường/secret manager.
- **Deploy:** Docker Compose cho môi trường nội bộ; Nginx HTTPS; volumes bền vững, backup định kỳ.

### 6.2. Nguyên tắc triển khai
- Thời gian lưu trong MongoDB là UTC; convert sang `Asia/Ho_Chi_Minh` khi áp dụng quy tắc và hiển thị.
- Server quyết định đúng giờ hay trễ, không tin thời gian do client gửi.
- Mọi endpoint nhận và trả dữ liệu theo schema Pydantic, dùng API version `/api/v1`.
- Có healthcheck, log cấu trúc, request ID và giám sát tác vụ định kỳ.
- Worker và Beat là các container/process độc lập; **chỉ chạy một scheduler Beat** cho mỗi lịch logical để tránh tạo job trùng, đồng thời vẫn cần khóa/idempotency ở DB.

## 7. Thiết kế MongoDB

> Ký hiệu `ObjectId` là kiểu dữ liệu MongoDB thực tế. Các mẫu JSON dưới đây là JSON minh họa (ObjectId/ISODate được diễn đạt bằng chuỗi để dễ đọc).

### 7.1. Collections

| Collection | Trường chính | Index/constraint quan trọng |
|---|---|---|
| `employees` | `employee_code`, `full_name`, `email`, `password_hash`, `role`, `must_change_password`, `token_version`, `failed_login_attempts`, `locked_until`, `department_id`, `manager_id`, `schedule_id`, `position`, `hire_date`, `status` (`active`/`inactive`) | unique `email`, unique `employee_code`; index `department_id,status`, `manager_id`, `role` |
| `departments` | `name`, `code`, `manager_id`, `is_active` | unique `code` |
| `tasks` | `title`, `description`, `creator_id`, `assignee_ids`, `department_id`, `status`, `priority`, `start_date`, `due_date`, `labels`, `checklist_items` (`id`, `title`, `done`) | index `assignee_ids,status`, `due_date`, `department_id`, `creator_id` |
| `daily_checkins` | `employee_id`, `business_date`, `shift_id`, `confirmed_at`, `deadline_at`, `status`, `task_snapshot` | unique `(employee_id,business_date,shift_id)` |
| `work_schedules` | `name`, `weekdays`, `timezone`, `checkin_deadline`, `is_active` | index `is_active` |
| `holidays` | `date`, `name`, `scope` | unique `(date,scope)` |
| `leave_requests` | `employee_id`, `from_date`, `to_date`, `day_part`, `type`, `status` | index `(employee_id,status,from_date,to_date)` |
| `notification_rules` | `code`, `enabled`, `time`, `trigger_basis`, `level`, `recipient_policy` | unique `code` |
| `notification_logs` | `employee_id`, `business_date`, `rule_id`, `level`, `status`, `attempts`, `provider_message_id` | unique `idempotency_key`; index `business_date,status` |
| `login_logs` | `user_id`, `email`, `success`, `reason`, `logged_in_at`, `ip`, `user_agent` | index `user_id,logged_in_at` |
| `audit_logs` | `actor_id`, `action`, `resource`, `resource_id`, `created_at`, `changes` | index `created_at`, `actor_id` |

**Ghi chú:** MVP **gộp tài khoản đăng nhập và hồ sơ nhân viên** vào collection `employees`; mọi tham chiếu nhân viên trong toàn hệ thống (`tasks.assignee_ids`, `daily_checkins.employee_id`, `leave_requests.employee_id`, `login_logs.user_id`, `audit_logs.actor_id`...) dùng thống nhất `employees._id`. `shift_id` dùng giá trị cố định như `default` trong MVP để unique index hoạt động nhất quán. Khi cần tách login khỏi hồ sơ (Phase 5), tách `accounts` tham chiếu ngược `employees._id`.

### 7.2. Ví dụ document `daily_checkins`
```json
{
  "_id": "<ObjectId>",
  "employee_id": "<ObjectId>",
  "business_date": "2026-11-17",
  "shift_id": "default",
  "timezone": "Asia/Ho_Chi_Minh",
  "deadline_at": "2026-11-17T02:00:00Z",
  "confirmed_at": "2026-11-17T01:45:00Z",
  "status": "on_time",
  "task_snapshot": [
    { "task_id": "<ObjectId>", "title": "Kiểm tra tiến độ dự án" }
  ],
  "note": "Ưu tiên xử lý ticket tồn",
  "created_at": "2026-11-17T01:45:00Z",
  "updated_at": "2026-11-17T01:45:00Z"
}
```

### 7.3. Ví dụ document `notification_logs`
```json
{
  "_id": "<ObjectId>",
  "idempotency_key": "EMP001:2026-11-17:DAILY_REMINDER_1:1",
  "employee_id": "<ObjectId>",
  "business_date": "2026-11-17",
  "rule_id": "<ObjectId>",
  "level": 1,
  "channel": "email",
  "recipient_email": "employee@example.com",
  "status": "sent",
  "attempts": 1,
  "sent_at": "2026-11-17T02:05:10Z",
  "provider_message_id": "example-id",
  "last_error": null
}
```

### 7.4. Nguyên tắc dữ liệu
- Nhúng `checklist_items` ngắn, có giới hạn vào task; tách collection riêng nếu checklist lớn, cần audit/permission độc lập.
- Lưu `task_snapshot` tại thời điểm check-in để báo cáo lịch sử không đổi khi task bị sửa về sau.
- Với báo cáo nhân viên chưa check-in, truy vấn nhân viên phải check-in và đối chiếu danh sách `daily_checkins` đã xác nhận; **không** chỉ query bản ghi có `status=not_checked_in` vì người chưa thao tác có thể chưa có document.
- Định nghĩa index/unique và chạy migration khi deploy.
- Xử lý cập nhật nhiều document theo nguyên tắc nhất quán; dùng MongoDB transaction khi thực sự cần và chạy MongoDB cấu hình hỗ trợ transaction.

## 8. REST API dự kiến

| Method | Endpoint | Quyền | Mục đích |
|---|---|---|---|
| POST | `/api/v1/auth/login` | Public | Đăng nhập |
| POST | `/api/v1/auth/logout` | Auth | Đăng xuất |
| GET | `/api/v1/auth/me` | Auth | Thông tin phiên |
| GET/POST | `/api/v1/employees` | HR/Admin | Danh sách/tạo nhân viên |
| GET/PATCH | `/api/v1/employees/{id}` | Theo quyền | Xem/cập nhật nhân viên |
| GET/POST | `/api/v1/departments` | HR/Admin | Danh sách/tạo phòng ban |
| GET/POST | `/api/v1/tasks` | Theo quyền | Danh sách/tạo task |
| GET/PATCH | `/api/v1/tasks/{id}` | Theo quyền | Chi tiết/cập nhật task |
| GET | `/api/v1/daily-checkins/today` | Employee | Danh sách task và trạng thái check-in hôm nay |
| POST | `/api/v1/daily-checkins/confirm` | Employee | Xác nhận checklist ngày hiện tại |
| GET | `/api/v1/daily-checkins/history` | Theo quyền | Lịch sử xác nhận |
| GET | `/api/v1/daily-checkins/team-status` | Manager/HR/Admin | Ai đã/chưa xác nhận trong ngày kèm tổng hợp (trạng thái suy ra, không chỉ bản ghi đã có) |
| GET | `/api/v1/reports/checkin-summary` | Manager/HR/Admin | Tổng hợp check-in |
| GET | `/api/v1/reports/task-summary` | Manager/HR/Admin | Tổng hợp tiến độ task |
| GET | `/api/v1/notifications` | Manager/Admin | Lịch sử gửi email theo phạm vi quyền (Manager: người nhận hoặc người được nhắc là mình/nhân viên trực tiếp; HR không xem) |
| GET | `/api/v1/notifications/summary` | Manager/Admin | Đếm theo trạng thái gửi cho báo cáo reminder (spec §10.1) |
| POST | `/api/v1/notifications/{id}/retry` | Admin | Gửi lại thông báo `failed` (đặt về `pending`; Beat tự đưa vào hàng đợi); ghi audit |
| GET | `/api/v1/notification-rules` | Admin | Xem quy tắc nhắc |
| PATCH | `/api/v1/notification-rules/{code}` | Admin | Bật/tắt hoặc đổi giờ một quy tắc (không đổi `code`, `level`, `recipient_policy`); ghi audit, Beat áp dụng trong vòng một phút |
| GET | `/api/v1/audit-logs` | Admin | Nhật ký thay đổi dữ liệu: lọc người thực hiện, hành động, tài nguyên, khoảng ngày nghiệp vụ; trường nhạy cảm bị che khi trả ra |
| GET | `/api/v1/audit-logs/actions` | Admin | Danh mục hành động kèm nhãn tiếng Việt để dựng ô lọc |
| GET | `/api/v1/login-logs` | Admin | Nhật ký đăng nhập: lọc email, kết quả, khoảng ngày |
| GET/POST | `/api/v1/leaves` | Theo quyền | Yêu cầu/xem nghỉ phép |
| POST | `/api/v1/leaves/{id}/approve` | HR/Manager | Duyệt nghỉ phép (quản lý trực tiếp hoặc HR/ADMIN) |
| POST | `/api/v1/leaves/{id}/reject` | HR/Manager | Từ chối nghỉ phép |
| POST | `/api/v1/leaves/{id}/cancel` | Chủ đơn/HR | Hủy đơn đang chờ hoặc đã duyệt |
| GET/POST | `/api/v1/work-schedules` | HR/Admin | Lịch làm việc chuẩn và override |
| PATCH | `/api/v1/work-schedules/{id}` | HR/Admin | Cập nhật, đặt mặc định hoặc ngừng lịch |
| GET/POST | `/api/v1/holidays` | Mọi người xem; HR/Admin thêm | Ngày lễ/ngày nghỉ công ty |
| DELETE | `/api/v1/holidays/{id}` | HR/Admin | Xóa ngày lễ |
| PATCH | `/api/v1/tasks/{id}/checklist` | Theo quyền | Thêm/sửa/xóa checklist con của task |
| GET | `/api/v1/health` | Internal | Healthcheck |

> Ghi chú: `notification_rules` quản lý qua `/settings/reminders`; nếu MVP chưa làm UI cho `work-schedules`/`holidays` thì khởi tạo qua seed/script, nhưng endpoint vẫn nên có để Admin chỉnh.

### 8.1. API xác nhận check-in
**Request** `POST /api/v1/daily-checkins/confirm`
```json
{
  "note": "Ưu tiên task A và B"
}
```

**Response** `200 OK`
```json
{
  "business_date": "2026-11-17",
  "status": "on_time",
  "confirmed_at": "2026-11-17T01:45:00Z",
  "deadline_at": "2026-11-17T02:00:00Z",
  "already_confirmed": false
}
```

- Server lấy employee từ phiên xác thực, không nhận `employee_id` tùy ý từ client.
- Gọi lại cùng ngày trả về `already_confirmed=true`, giữ nguyên `confirmed_at` đầu tiên.
- Nếu không có nghĩa vụ check-in, API trả trạng thái miễn trừ hoặc mã lỗi nghiệp vụ rõ ràng theo thiết kế thống nhất.
- Trả lỗi API theo format nhất quán, ví dụ `{ "code": "...", "message": "...", "details": {} }`.

### 8.2. Chuẩn chung cho mọi endpoint

**Phân trang (list endpoints):** query `page` (mặc định 1), `limit` (mặc định 20, tối đa 100). Response:
```json
{ "items": [ ... ], "page": 1, "limit": 20, "total": 134 }
```
Lọc/sắp xếp phía server; mọi list đều phân trang (không trả toàn bộ collection).

**Bảng mã lỗi nghiệp vụ (ổn định cho frontend/test):**

| HTTP | `code` | Ý nghĩa |
|---|---|---|
| 401 | `UNAUTHENTICATED` | Chưa đăng nhập / phiên hết hạn |
| 403 | `FORBIDDEN_ROLE` | Vai trò không đủ quyền |
| 403 | `FORBIDDEN_SCOPE` | Ngoài phạm vi phòng ban/nhóm được cấp |
| 404 | `NOT_FOUND` | Không tồn tại hoặc ngoài phạm vi (ẩn tồn tại) |
| 409 | `ALREADY_CONFIRMED` | Đã check-in trong ngày (trả về bản ghi cũ) |
| 409 | `DUPLICATE_UNIQUE` | Vi phạm unique (email, employee_code, code) |
| 422 | `VALIDATION_ERROR` | Sai schema đầu vào |
| 423 | `ACCOUNT_LOCKED` | Khóa tạm do đăng nhập sai nhiều lần |
| 401 | `INVALID_CREDENTIALS` | Sai email/mật khẩu hoặc tài khoản bị vô hiệu hóa (cố ý không phân biệt) |
| 403 | `CSRF_FAILED` | Thiếu/sai mã CSRF với request đổi dữ liệu bằng cookie phiên |
| 403 | `PASSWORD_CHANGE_REQUIRED` | Còn mật khẩu tạm, phải đổi trước khi dùng chức năng khác |
| 409 | `DEPARTMENT_HAS_ACTIVE_EMPLOYEES` | Không thể lưu trữ phòng ban khi còn nhân viên đang làm việc |
| 500 | `INTERNAL_ERROR` | Lỗi hệ thống không lường trước (chi tiết chỉ nằm trong log theo `request_id`) |
| 429 | `RATE_LIMITED` | Vượt giới hạn tần suất |
| 409 | `NOT_REQUIRED_TODAY` | Không có nghĩa vụ check-in hôm nay; `details.reason` = `inactive`/`holiday`/`not_working_day`/`leave` |
| 409 | `LEAVE_CONFLICT` | Đơn nghỉ trùng thời gian với đơn đang chờ/đã duyệt của cùng người (nghỉ sáng + nghỉ chiều cùng ngày không trùng) |
| 409 | `LEAVE_NOT_PENDING` | Đơn đã được xử lý, không duyệt/từ chối lại |
| 409 | `LEAVE_NOT_CANCELLABLE` | Chỉ hủy được đơn đang chờ hoặc đã duyệt |
| 403 | `FORBIDDEN_SCOPE` (hủy) | Chủ đơn hủy đơn đã duyệt từ ngày bắt đầu nghỉ trở đi: phải liên hệ HR/ADMIN |
| 422 | `VALIDATION_ERROR` + `details.rule` | `LEAVE_START_DATE` (xin ngày đã qua), `LEAVE_NO_WORKING_DAYS` (không có ngày làm việc), `LEAVE_REJECT_NOTE` (từ chối thiếu lý do), `LEAVE_CANCEL_NOTE` (HR hủy đơn đã bắt đầu thiếu lý do) |
| 409 | `DEFAULT_SCHEDULE_REQUIRED` | Không bỏ/ngừng lịch mặc định duy nhất; đặt lịch khác làm mặc định trước |

**Phạm vi RBAC (MVP — một cấp):** MANAGER chỉ thao tác/báo cáo trên nhân viên có `manager_id == current_user._id` (không đệ quy cây tổ chức). HR/ADMIN theo toàn công ty. EMPLOYEE chỉ dữ liệu của chính mình. **Màn theo dõi nhóm của MANAGER (Tổng quan check-in, Nhóm hôm nay, báo cáo task theo người phụ trách) chỉ gồm nhân viên báo cáo trực tiếp, không gồm chính quản lý**; quản lý xem trạng thái của mình ở màn Hôm nay. Đơn nghỉ phép, task và nhật ký thông báo vẫn dùng phạm vi "mình + nhóm". Truy cập ngoài phạm vi trả `FORBIDDEN_SCOPE` hoặc `NOT_FOUND` theo chính sách thống nhất (mặc định: ẩn tồn tại ⇒ 404).

## 9. Scheduler, notification và timezone

### 9.1. Cấu hình mặc định
```env
APP_ENV=development
APP_TIMEZONE=Asia/Ho_Chi_Minh
CHECKIN_DEADLINE=09:00
REMINDER_1_TIME=09:05
REMINDER_2_ENABLED=true
REMINDER_2_TIME=09:30
ESCALATION_ENABLED=false
ESCALATION_TIME=10:00
MONGODB_URI=mongodb://mongo:27017
MONGODB_DB=employee_task_management
REDIS_URL=redis://redis:6379/0
SMTP_HOST=
SMTP_PORT=587
SMTP_USERNAME=
SMTP_PASSWORD=
SMTP_FROM=
FRONTEND_BASE_URL=http://localhost:3000
```

> Đây là **mẫu tên biến môi trường**, không phải tệp chứa thông tin bí mật. Biến production cần được quản lý bằng secret và không commit vào Git.

### 9.2. Thuật toán job nhắc
1. Beat kích hoạt tại `09:05` theo timezone doanh nghiệp. Tránh lệch lịch do timezone của container.
2. Tính `business_date`; lấy danh sách nhân viên đang làm việc có lịch check-in ngày đó.
3. Loại trừ ngày lễ/ngày không làm việc, tài khoản inactive, và **nghỉ phép phủ deadline 09:00** (`day_part` = `full` hoặc `morning`). Nghỉ `afternoon` **không** được loại trừ.
4. Đọc check-in hiện có. Nếu chưa xác nhận, thực hiện upsert `notification_logs` với `idempotency_key` duy nhất.
5. Chỉ enqueue những thông báo mới tạo hợp lệ.
6. Worker lấy thông báo, kiểm tra lại trạng thái và điều kiện, gửi qua nhà cung cấp email, ghi kết quả.
7. Nếu lỗi tạm thời, retry có backoff; nếu lỗi xác thực/cấu hình, đánh dấu thất bại và cảnh báo Admin.
8. Có cơ chế catch-up khi scheduler bỏ lỡ lịch: kiểm tra chạy bù có giới hạn, tránh nhắc vô nghĩa quá muộn; phạm vi và TTL catch-up cần cấu hình.

**Triển khai (Phase 3, `backend/app/features/notifications/` và `backend/app/workers/`):**
- Beat chạy tác vụ `notifications.tick` **mỗi phút**; tick đọc `notification_rules` trong DB, tính giờ nhắc theo múi giờ lịch của TỪNG nhân viên (`rule_due_at`), và chỉ xét quy tắc đang trong cửa sổ `[giờ nhắc, giờ nhắc + NOTIFICATION_CATCHUP_MINUTES)` (mặc định 60 phút, chính là cơ chế chạy bù).
- Chỉ nhắc người **chưa xác nhận VÀ đã quá hạn của chính họ**, dùng chung hàm `resolve_status` với màn "Hôm nay" nên không bao giờ lệch (loại người đã xác nhận, nghỉ phép phủ hạn, ngày lễ, ngày không làm việc, tài khoản ngừng).
- Khi chạy bù sau gián đoạn qua nhiều mốc, mỗi người chỉ nhận **một** thư: quy tắc mức cao nhất đang trong cửa sổ (không dồn nhắc lần 1 và lần 2).
- Báo quản lý (`MANAGER_ESCALATION`, mức 3, mặc định tắt): **một thư tổng hợp** cho mỗi (quản lý trực tiếp, ngày) liệt kê người vẫn chưa xác nhận; nhân viên không có quản lý bị bỏ qua (MVP một cấp).
- Tác vụ `notifications.send` nhận thông báo bằng thao tác nguyên tử (`claim`: `pending|retrying` → `sending`), **kiểm tra lại điều kiện lúc gửi** (TC08), gửi qua SMTP rồi ghi `sent` kèm `Message-ID`. Lỗi tạm thời (mạng, timeout, 4xx) thử lại với backoff `NOTIFICATION_RETRY_BASE_SECONDS × 5^(n-1)` tối đa `NOTIFICATION_MAX_ATTEMPTS` lần; lỗi vĩnh viễn (sai tài khoản, 5xx, thiếu `SMTP_HOST`) `failed` ngay. `failed` ghi log mức ERROR để Admin theo dõi; giao diện xem nhật ký thuộc Phase 4.
- Thông báo bị bỏ quên (Redis mất tin nhắn, worker chết, TC15) được tick đưa lại vào hàng đợi; `claim` nguyên tử bảo đảm gửi lại không gây gửi trùng. Khoảng hở còn lại: worker chết đúng giữa lúc SMTP đã nhận thư và lúc ghi `sent` có thể gửi thêm một thư nhắc thừa.
- `EMAIL_REDIRECT_TO`: khi đặt, mọi email chuyển về địa chỉ đó (tiêu đề ghi người nhận gốc) để thử mà không làm phiền người thật.
- `notification_logs` lưu thêm `recipient_id`, `rule_code`, `employee_ids` (những người được nhắc tới; thư nhắc nhân viên có đúng một phần tử), `next_retry_at`, `locked_at` ngoài các trường ở §7.3.

### 9.3. Nội dung email tham khảo
**Subject:** `[Daily Task] Bạn chưa xác nhận công việc ngày 17/11/2026`

> Chào [Tên nhân viên],  
> Hệ thống chưa ghi nhận xác nhận checklist công việc của bạn trước 09:00 hôm nay.  
> Vui lòng truy cập [Đường dẫn Daily Check-in] để xem và xác nhận kế hoạch công việc.  
> Nếu bạn đang nghỉ phép hoặc không có lịch làm việc, vui lòng liên hệ HR/Manager để cập nhật lịch.  
> — Hệ thống quản lý công việc nội bộ

## 10. Dashboard & báo cáo

### 10.1. KPI
- Tổng nhân viên active, số nhân viên có nghĩa vụ check-in hôm nay.
- Số người đúng giờ, trễ, chưa check-in, được miễn trừ.
- **Tỷ lệ check-in đúng giờ** = `on_time / required` (không tính `exempt` vào mẫu số).
- Số task `todo`, `in_progress`, `blocked`, `done`, trễ deadline.
- Tổng email nhắc đã gửi, thất bại, bị hủy, cần xử lý thủ công.

### 10.2. Bộ lọc
Khoảng ngày, phòng ban, quản lý, nhân viên, trạng thái check-in, trạng thái task. Manager chỉ xem phạm vi nhân viên trực thuộc được cấp quyền, không gồm chính mình: số đếm, danh sách "Cần chú ý" và Nhóm hôm nay dùng cùng một tập người. Cột task theo người phụ trách cũng bỏ quản lý; tổng task vẫn gồm task giao cho nhóm và task của chính quản lý.

### 10.3. Báo cáo
- Daily check-in report: nhân viên nào chưa xác nhận, xác nhận trễ, thời gian xác nhận.
- Task progress report: phân bổ task theo trạng thái/phòng ban/assignee.
- Reminder report: số lượt gửi, kết quả gửi, nguyên nhân lỗi.
- Xuất CSV/Excel là chức năng ưu tiên giai đoạn 2.

## 11. Yêu cầu phi chức năng

### 11.1. Bảo mật
- HTTPS ở môi trường production; mã hóa kết nối MongoDB nếu truy cập qua mạng.
- RBAC tại backend; không trả dữ liệu nhạy cảm dư thừa qua API.
- Password hash Argon2id; tránh log mật khẩu, token, SMTP secret.
- Rate limit auth và API nhạy cảm; chống CSRF nếu xác thực qua cookie.
- Log chỉnh sửa dữ liệu nhân viên, đổi quyền, cấu hình email và gửi nhắc.
- Tài khoản email gửi nên có quyền tối thiểu; dùng app password/OAuth khi nhà cung cấp yêu cầu.
- Cấu hình retention và quyền truy cập log phù hợp chính sách công ty.

### 11.2. Độ tin cậy
- Job nhắc không bị phụ thuộc việc có client truy cập website.
- Chống gửi trùng trong các lần chạy lại; worker chịu được lỗi tạm thời.
- Có healthcheck, cảnh báo nếu Beat/Worker không hoạt động hoặc email thất bại hàng loạt.
- MongoDB sao lưu định kỳ và kiểm thử khả năng restore.

### 11.3. Hiệu năng & mở rộng
- MVP phục vụ quy mô vài chục đến vài trăm nhân viên, thiết kế index trước khi đưa vào vận hành.
- API danh sách có phân trang, lọc phía server.
- Dashboard dùng aggregation có kiểm soát, tránh full collection scan.
- Tách các container frontend, backend, worker, beat, MongoDB, Redis.

## 12. Cấu trúc repository đề xuất

```text
employee-task-management/
├── frontend/                   # React + Vite + TypeScript
│   ├── src/
│   │   ├── app/                 # entry, router, providers
│   │   ├── pages/               # route-level views
│   │   ├── features/            # auth, checkin, tasks, employees... (mỗi feature tự chứa)
│   │   ├── components/          # UI dùng chung
│   │   ├── lib/                 # api client, query client, utils
│   │   └── types/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── package.json
├── backend/                    # FastAPI — tổ chức theo TÍNH NĂNG (feature-based)
│   ├── app/
│   │   ├── api/v1.py             # gom router các feature dưới /api/v1 (không chứa logic)
│   │   ├── core/                 # config, security, errors, roles, password policy, logging
│   │   ├── db/                   # client Mongo, tên collection, index
│   │   ├── shared/               # kiểu/tiện ích dùng chung >= 2 feature (pagination, object_id...)
│   │   ├── features/
│   │   │   ├── auth/             # router, service, deps, schemas, cookies, csrf, login_log_repository
│   │   │   ├── employees/        # router, service, repository, schemas, permissions, queries, factory
│   │   │   ├── departments/
│   │   │   ├── audit/
│   │   │   ├── health/
│   │   │   └── …                 # tasks, checkin, notifications (Phase 2–3): mỗi feature một thư mục
│   │   │       └── tests/        # test đặt cạnh code của feature
│   │   ├── workers/              # (Phase 3) celery app, beat schedule, tasks
│   │   ├── cli/                  # seed và các lệnh chạy một lần
│   │   └── main.py               # chỉ lắp ráp app
│   ├── pytest.ini
│   ├── requirements.txt / requirements-dev.txt
│   └── Dockerfile
├── infra/
│   └── nginx/                    # (Production) HTTPS reverse proxy
├── scripts/                      # backup, restore, migration có version
├── docker-compose.yml
├── .env.example
├── docs/spec.md
└── README.md
```

**Quy ước tổ chức code** (skill `code-structure`): chia theo tính năng, mỗi file một trách nhiệm (`router`, `service`,
`repository`, `schemas`, `permissions`...), phụ thuộc một chiều `router → service → repository → db`, code chỉ dùng trong
một feature thì nằm trong feature đó. `__init__.py` của feature không import `router` để tránh import vòng (`api/v1.py`
import thẳng `features.<x>.router`).

## 13. Kiểm thử và tiêu chí nghiệm thu

### 13.1. Test cases bắt buộc
| ID | Kịch bản | Kết quả kỳ vọng |
|---|---|---|
| TC01 | A xác nhận 08:45 | `on_time`, không gửi email |
| TC02 | B chưa xác nhận lúc 09:05 | Gửi đúng 1 email nhắc lần 1 |
| TC03 | B xác nhận 09:10 | `late`, không gửi nhắc lần 2 |
| TC04 | C không xác nhận đến 09:30 | Gửi nhắc lần 2 nếu bật |
| TC05 | D đang nghỉ phép được duyệt | `exempt`, không gửi email |
| TC06 | Nhân viên inactive | Không yêu cầu check-in, không gửi nhắc |
| TC07 | Beat chạy lặp cùng lịch | Không tạo 2 notification cùng idempotency key |
| TC08 | Worker xử lý khi check-in vừa được xác nhận | Hủy email chưa gửi |
| TC09 | SMTP timeout | Có retry/backoff và log lỗi, không retry vô hạn |
| TC10 | Employee truy cập task của người khác | API trả 403 hoặc 404 theo chính sách |
| TC11 | Xác nhận hai lần trong ngày | Giữ timestamp xác nhận đầu tiên |
| TC12 | Lúc 09:00 theo `Asia/Ho_Chi_Minh` | So sánh deadline chính xác, không lệch UTC |
| TC13 | Hôm nay không phải ngày làm việc | Không bắt buộc check-in |
| TC14 | Manager xem báo cáo phòng ban khác | Không được xem nếu không có quyền |
| TC15 | Khởi động lại Docker/worker | Dữ liệu vẫn còn và job hoạt động lại |
| TC16 | E nghỉ phép buổi sáng đã duyệt | `exempt`, không gửi email |
| TC17 | F nghỉ phép buổi chiều | Vẫn phải check-in sáng; chưa xác nhận lúc 09:05 ⇒ gửi nhắc 1 |
| TC18 | Báo cáo "chưa check-in" khi nhân viên chưa có document | Vẫn liệt kê đúng (suy ra từ nghĩa vụ, không dựa document) |
| TC19 | Đăng nhập sai 6 lần liên tiếp | Lần thứ 6 trả `ACCOUNT_LOCKED`, khóa tạm |
| TC20 | Nhân viên đăng nhập lần đầu | Buộc đổi mật khẩu (`must_change_password`) trước khi dùng |

### 13.2. Definition of Done cho MVP
- Có seed khởi tạo an toàn: 1 tài khoản ADMIN (mật khẩu đổi lần đầu), 1 `work_schedule` mặc định (T2–T6, deadline 09:00, `Asia/Ho_Chi_Minh`), bộ `notification_rules` mặc định (nhắc 1 lúc 09:05, nhắc 2 lúc 09:30, escalation tắt), và vài `holidays` mẫu. Script seed idempotent (chạy lại không tạo trùng).
- Employee thực hiện check-in và xem lịch sử thực tế.
- Manager/HR xem được danh sách thiếu check-in theo quyền.
- Email nhắc hoạt động đúng lịch và không bị gửi lặp trong các kịch bản kiểm thử.
- Có test tự động cho các quy tắc đúng giờ, nghỉ phép, phân quyền, idempotency.
- Có `.env.example`, README chạy local/Docker, hướng dẫn cấu hình SMTP và backup.
- Có log để tra cứu email gửi lỗi, có cơ chế xử lý sự cố.

## 14. Lộ trình phát triển

### Phase 1 — Foundation
- Khởi tạo monorepo, Docker Compose, MongoDB, Redis, FastAPI, React + Vite.
- Auth, roles/permissions, models, index/migrations, nhân sự và phòng ban.

### Phase 2 — Tasks & Check-in
- CRUD task, checklist con, trang Daily Check-in, lịch làm việc và nghỉ phép.
- API xác nhận, phân biệt đúng giờ/trễ/miễn trừ.

### Phase 3 — Automation
- Celery Beat/Worker, notification rules, gửi SMTP/API, retry, chống gửi trùng.
- Notification logs, test lỗi và kiểm thử thời gian.

### Phase 4 — Dashboard & production
- Dashboard và các báo cáo, audit logs, phân quyền nâng cao.
- HTTPS, backup, monitoring, staging, UAT và triển khai production.

### Phase 5 — Mở rộng (tùy chọn)
- SSO/LDAP, nhiều chi nhánh/múi giờ/ca, nhắc deadline task, KPI, export Excel, tích hợp chấm công/tính lương.

## 15. Hướng dẫn dành cho AI Coding Agent

1. Sử dụng tài liệu này làm **nguồn yêu cầu chính**; không tự bổ sung module ngoài MVP khi chưa được yêu cầu.
2. Triển khai theo các phase ở Mục 14, đảm bảo từng phase chạy được độc lập và có test.
3. Ưu tiên code dễ bảo trì: router → service → repository, schema request/response riêng.
4. Không hardcode password/API key/SMTP password; luôn cập nhật `.env.example`.
5. MongoDB phải có index setup/migration và sử dụng `ObjectId` thống nhất.
6. Mọi logic ngày/giờ nghiệp vụ phải có test cho UTC và `Asia/Ho_Chi_Minh`.
7. Kiểm tra RBAC ở tất cả endpoint; không tin ID nhân viên từ client cho check-in cá nhân.
8. Scheduler cần idempotency, log, retry an toàn và cơ chế xử lý khi bị bỏ lỡ lịch.
9. Giao diện tiếng Việt, responsive, hỗ trợ loading/error/empty state và xác nhận hành động quan trọng.
10. Sau mỗi phase, cập nhật README gồm lệnh chạy, seed data, test và các hạn chế còn lại.

---

**Lưu ý:** Đây là đặc tả triển khai ban đầu (proposed specification). Các mục lịch nhắc, chính sách nghỉ phép, quy mô, tên miền, email provider và mô hình nhiều ca cần được chốt với công ty trước khi đưa vào production.
