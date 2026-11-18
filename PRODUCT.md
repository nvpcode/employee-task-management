# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Hệ thống dùng nội bộ trong một doanh nghiệp Việt Nam (vài chục đến vài trăm nhân viên), giao diện tiếng Việt, truy cập
qua mạng của công ty bằng **máy tính hoặc điện thoại** (cả hai đều phổ biến, chưa có thiết bị nào chiếm ưu thế).

Bốn nhóm người dùng, mỗi nhóm một công việc chính:

- **Nhân viên (EMPLOYEE)** — nhóm đông nhất, dùng hằng ngày. Công việc: trước 09:00 mỗi ngày làm việc, xem danh sách
  công việc được giao và bấm xác nhận kế hoạch trong ngày. Dùng trong vài chục giây, thường lúc vừa bắt đầu ngày làm.
- **Quản lý (MANAGER)** — giao việc cho nhóm trực tiếp của mình và xem ai trong nhóm đã/chưa xác nhận, ai trễ.
- **Nhân sự (HR)** — quản lý hồ sơ nhân viên, phòng ban, lịch làm việc/ngày nghỉ; xem báo cáo check-in toàn công ty.
- **Quản trị viên (ADMIN)** — cấu hình hệ thống, tài khoản, quy tắc nhắc, nhật ký email.

## Product Purpose

Giúp doanh nghiệp quản lý nhân sự, giao việc và đảm bảo mỗi nhân viên **xác nhận kế hoạch công việc trước 09:00** mỗi
ngày làm việc. Hệ thống tự gửi email nhắc người chưa xác nhận và cho quản lý/HR theo dõi tỷ lệ xác nhận, người trễ,
nhiệm vụ quá hạn và lịch sử nhắc nhở.

Thành công nghĩa là: nhân viên xác nhận xong trong vài chục giây; quản lý/HR không phải hỏi từng người; email nhắc đúng
người, đúng lúc, không gửi trùng.

## Positioning

Khác với chấm công hay công cụ quản lý dự án thông thường: hệ thống **không coi đăng nhập là bằng chứng đã sẵn sàng làm
việc**. Nhân viên phải chủ động xác nhận danh sách công việc của ngày (một lần mỗi ngày làm việc), hệ thống ghi nhận
thời điểm theo máy chủ, phân biệt đúng giờ / trễ / được miễn trừ (nghỉ phép, ngày lễ), và tự nhắc qua email mà không phụ
thuộc người dùng đang mở website.

## Operating Context

- Mốc giờ nghiệp vụ cố định: hạn xác nhận 09:00 theo múi giờ `Asia/Ho_Chi_Minh`; nhắc lần 1 lúc 09:05, lần 2 lúc 09:30;
  báo quản lý lúc 10:00 (mặc định tắt). Cấu hình được trong cài đặt.
- Ngày áp dụng theo lịch của từng nhân viên; loại trừ ngày lễ, nghỉ phép đã duyệt (kể cả nghỉ nửa ngày) và nhân viên
  đã vô hiệu hóa.
- Email là kênh nhắc chính; mẫu email không chứa dữ liệu nhân sự nhạy cảm.
- Phiên bản đầu (MVP) chỉ có một ca/ngày; mô hình nhiều ca, nhiều chi nhánh, SSO nằm ngoài phạm vi.

## Capabilities and Constraints

- Đã có (Phase 1): đăng nhập/đổi mật khẩu bắt buộc lần đầu, khóa tài khoản khi sai nhiều lần, phân quyền theo vai trò,
  API và danh sách nhân viên/phòng ban.
- Sắp có: task và checklist, trang Daily Check-in, lịch làm việc và nghỉ phép, email nhắc tự động, dashboard/báo cáo.
- Ràng buộc nghiệp vụ: một xác nhận mỗi nhân viên mỗi ngày (gọi lại không đổi giờ xác nhận đầu tiên); server quyết định
  đúng giờ/trễ, không tin giờ do trình duyệt gửi; phạm vi quyền một cấp (quản lý chỉ thấy nhân viên trực tiếp của mình).
- Thuật ngữ giao diện: "Xác nhận kế hoạch hôm nay", "đúng giờ", "trễ", "chưa xác nhận", "miễn trừ".
- Chưa quyết định: tên chính thức của hệ thống ("EDTMS" chỉ là tên tạm), nhà cung cấp email, chính sách duyệt nghỉ phép.

## Brand Commitments

Chưa có nhận diện thương hiệu bắt buộc (tên hệ thống, logo, màu, giọng văn): giao diện được tự do xác định. Tên
"EDTMS" chỉ là tên tạm thời trong tài liệu kỹ thuật, không phải cam kết thương hiệu.

## Evidence on Hand

Chưa có nội dung thật (logo, ảnh, số liệu, lời chứng thực) để dùng. Không được bịa số liệu, tên khách hàng hay nhận xét.
Đặc tả nghiệp vụ nằm ở `docs/spec.md`; dữ liệu hiển thị trong giao diện hiện chỉ là dữ liệu thử.

## Product Principles

1. **Nhanh với người dùng hằng ngày**: hành động chính của nhân viên (xem việc, xác nhận) phải xong trong vài chục giây,
   trên cả máy tính lẫn điện thoại, không cần học.
2. **Trung thực về trạng thái**: đúng giờ, trễ, chưa xác nhận, miễn trừ luôn rõ ràng và nhất quán ở mọi màn hình; không
   dùng màu hay từ ngữ gây hiểu nhầm hoặc làm nhân viên cảm thấy bị giám sát vô lý.
3. **Quyền và phạm vi minh bạch**: mỗi vai trò chỉ thấy đúng dữ liệu của mình; ẩn menu chỉ là trải nghiệm, quyền thật do
   máy chủ kiểm tra.
4. **Công cụ làm việc, không phải trang giới thiệu**: ưu tiên dễ quét, dễ so sánh, nhất quán; sự tinh tế nằm ở chi tiết
   chứ không ở hiệu ứng.
5. **Bình tĩnh khi có sự cố**: lỗi, trạng thái trống, đang tải đều được thiết kế; thông báo lỗi nói rõ phải làm gì.

## Accessibility & Inclusion

Mục tiêu chuẩn thông thường: đạt WCAG AA (độ tương phản, điều hướng bằng bàn phím, trình đọc màn hình, màu không phải
kênh duy nhất truyền đạt trạng thái). Chưa có nhu cầu đặc biệt nào được xác nhận (người lớn tuổi, thiết bị yếu...).
