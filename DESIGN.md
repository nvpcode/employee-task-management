---
name: EDTMS
description: Sổ ghi đầu ngày — giao diện điềm tĩnh, đáng tin cho công cụ nhân sự dùng mỗi sáng
colors:
  canvas: "#f6f5f0"
  surface: "#ffffff"
  ink: "#16302d"
  ink-muted: "#4b5d5a"
  placeholder: "#66776f"
  line: "#dedcd2"
  line-soft: "#e9e7df"
  accent: "#1d5f57"
  accent-strong: "#154a44"
  accent-soft: "#dfeeea"
  success: "#17633a"
  success-soft: "#e1f1e7"
  warning: "#7a4a00"
  warning-soft: "#fbeed3"
  warning-strong: "#5c3600"
  danger: "#9f2419"
  danger-soft: "#fbe8e5"
  quiet: "#4b5d5a"
  quiet-soft: "#ebeae3"
typography:
  title:
    fontFamily: "Be Vietnam Pro, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.625rem"
    fontWeight: 600
    lineHeight: 1.2
  heading:
    fontFamily: "Be Vietnam Pro, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "1.125rem"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "Be Vietnam Pro, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Be Vietnam Pro, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 500
    lineHeight: 1.4
  meta:
    fontFamily: "Be Vietnam Pro, Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 500
    lineHeight: 1.4
rounded:
  md: "6px"
  lg: "8px"
  full: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "16px"
  xl: "24px"
  2xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.surface}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.accent-strong}"
  button-primary-disabled:
    backgroundColor: "{colors.line-soft}"
    textColor: "{colors.ink-muted}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "44px"
  button-caution:
    backgroundColor: "{colors.warning}"
    textColor: "{colors.surface}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "44px"
  button-caution-hover:
    backgroundColor: "{colors.warning-strong}"
  button-ghost:
    textColor: "{colors.ink-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "44px"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body}"
    rounded: "{rounded.md}"
    padding: "0 12px"
    height: "44px"
  nav-item:
    textColor: "{colors.ink-muted}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "0 14px"
    height: "44px"
  nav-item-active:
    backgroundColor: "{colors.accent-soft}"
    textColor: "{colors.accent-strong}"
  status-label-strong:
    backgroundColor: "{colors.quiet-soft}"
    textColor: "{colors.quiet}"
    typography: "{typography.meta}"
    rounded: "{rounded.full}"
    padding: "4px 10px"
  alert-danger:
    backgroundColor: "{colors.danger-soft}"
    textColor: "{colors.danger}"
    typography: "{typography.label}"
    rounded: "{rounded.md}"
    padding: "10px 12px"
---

# Design System: EDTMS

## Overview

**Creative North Star: "Sổ ghi đầu ngày"**

Giao diện là một cuốn sổ ghi đầu ngày làm việc: ngắn gọn, ngăn nắp, trả lời thẳng thắn câu hỏi "ai đã xác nhận, ai chưa". Nền giấy ấm, mực xanh rêu đậm, một màu nhấn duy nhất; mọi thứ khác lùi lại để nội dung và trạng thái đọc được trong vài giây. Hình ảnh dấu hiệu thương hiệu (nửa mặt trời trên đường chân trời) gợi mốc buổi sáng, không trang trí.

Đây là công cụ làm việc, không phải trang giới thiệu. Sự tinh tế nằm ở chi tiết: khoảng cách đều, nhãn luôn hiện, trạng thái luôn rõ, vùng chạm đủ lớn trên điện thoại. Mật độ vừa phải: đủ thoáng để người dùng hằng ngày không mệt, đủ gọn để HR quét danh sách dài.

Hệ thống cố ý điềm đạm. Nó không tạo cảm giác bị theo dõi hay bị chấm điểm; trạng thái được nêu trung thực nhưng không bị phóng đại.

**Key Characteristics:**
- Một họ phông (Be Vietnam Pro, đóng gói sẵn), phân cấp bằng cỡ chữ và độ đậm.
- Một màu nhấn (xanh thông), còn lại là trung tính ấm và bộ màu trạng thái.
- Phẳng theo mặc định: phân lớp bằng nền và viền mảnh, bóng chỉ cho thứ nổi lên trên nội dung.
- Trạng thái luôn có biểu tượng + chữ + màu; trạng thái bình thường im lặng, ngoại lệ nổi bật.
- Điện thoại là công dân hạng nhất: vùng chạm 44px, danh sách xếp chồng thay vì bảng bị cắt.

## Colors

Bảng màu hẹp, ấm và tối: giấy kem, mực xanh rêu, một điểm nhấn xanh lục-ngọc đậm. Mọi cặp chữ/nền đều đạt WCAG AA (≥4.5:1, đã đo bằng số).

### Primary
- **Xanh Thông Sớm** (`#1d5f57`): màu nhấn duy nhất. Nút chính, liên kết, dấu hiệu thương hiệu, vòng focus, con trỏ nhập. Chữ trắng trên nền này đạt 7.43:1. Hover/active dùng bản đậm hơn (`#154a44`), nền mục đang chọn dùng bản nhạt (`#dfeeea`).

### Neutral
- **Giấy Ấm** (`#f6f5f0`): nền trang.
- **Giấy Trắng** (`#ffffff`): bề mặt của thẻ, bảng, form, header, thanh điều hướng.
- **Mực Xanh Rêu** (`#16302d`): chữ chính (14.05:1 trên giấy trắng).
- **Mực Xanh Rêu Nhạt** (`#4b5d5a`): chữ phụ, tiêu đề cột, trạng thái trung tính (6.97:1).
- **Gợi Ý** (`#66776f`): chữ gợi ý trong ô nhập (4.74:1); tắt độ mờ mặc định của Firefox để giữ độ tương phản.
- **Đường Kẻ** (`#dedcd2`) và **Đường Kẻ Nhạt** (`#e9e7df`): viền, đường phân cách, nền nút vô hiệu hóa.

### Status
- **Thành Công** (`#17633a` trên `#e1f1e7`), **Cảnh Báo** (`#7a4a00` trên `#fbeed3`, cho "trễ", "chưa xác nhận · quá hạn", task quá hạn, đang vướng), **Nguy Hiểm** (`#9f2419` trên `#fbe8e5`, chỉ cho lỗi thật và ưu tiên "Khẩn"; không dùng cho "quá hạn"), **Trung Tính** (`#4b5d5a` trên `#ebeae3`, cho "ngừng hoạt động", "chưa xác nhận" còn hạn, "miễn trừ").

### Named Rules
**Quy tắc Một Giọng.** Màu nhấn xanh thông chỉ dùng cho thứ người dùng có thể hành động hoặc đang ở đó (nút chính, mục đang chọn, liên kết, focus). Không tô màu nhấn lên nội dung tĩnh, tiêu đề hay trang trí; sự hiếm hoi của nó là điểm mấu chốt.

**Quy tắc Ba Kênh.** Trạng thái luôn truyền đạt qua ba kênh cùng lúc: biểu tượng, chữ và màu. Màu không bao giờ là kênh duy nhất.

## Typography

**Display Font:** Be Vietnam Pro (fallback: Segoe UI, system-ui, -apple-system, Helvetica Neue, Arial, sans-serif)
**Body Font:** Be Vietnam Pro (cùng họ phông)

**Character:** Một họ phông thiết kế riêng cho tiếng Việt, dấu thanh và dấu mũ rõ ràng ở cỡ nhỏ. Điềm đạm, hơi rộng, đọc dễ. Đóng gói sẵn (OFL) nên hiển thị giống nhau trên Windows, Mac, Android và chạy được khi mạng nội bộ không ra internet.

### Hierarchy
- **Title** (600, 1.625rem, 1.2): tiêu đề trang (một lần mỗi trang). Dùng `text-wrap: balance`.
- **Heading** (600, 1.125rem, 1.35): tên hệ thống ở header, tiêu đề phụ.
- **Body** (400, 1rem, 1.55): nội dung chính và giá trị trong ô nhập (16px giữ iOS không tự phóng to). Độ rộng đoạn văn ≤ `65ch` (`max-w-prose`).
- **Label** (500, 0.9375rem, 1.4): nhãn trường, nút, mục điều hướng, ô bảng, văn bản mô tả trang.
- **Meta** (500 hoặc 600, 0.8125rem, 1.4): gợi ý dưới ô nhập, thông tin phụ, tiêu đề cột bảng, nhãn trạng thái.

### Named Rules
**Quy tắc Một Họ Phông.** Không thêm họ phông thứ hai. Phân cấp đến từ cỡ chữ, độ đậm và khoảng cách; mã số, mã nhân viên dùng `tabular-nums` để cột số thẳng hàng.

## Layout

Khung ứng dụng gồm header cao 56px (thương hiệu bên trái, menu người dùng bên phải), bên dưới là điều hướng và vùng nội dung. Từ màn hình `md` (768px) trở lên điều hướng là thanh bên rộng 224px; dưới đó là thanh ngang cuộn được ngay dưới header. Nội dung căn giữa với độ rộng tối đa `max-w-5xl`, đệm 16px trên điện thoại và 32px trên màn hình rộng.

Nhịp khoảng cách theo bội của 4px: khoảng cách giữa nhãn và ô nhập 6px, giữa các trường 16-20px, đệm thẻ 24px (32px từ `sm`). Dữ liệu dạng bảng ở màn hình rộng chuyển thành danh sách hàng xếp chồng trên điện thoại, mỗi hàng đủ mọi thông tin quan trọng; không có cột nào bị cắt ngoài màn hình.

Mọi vùng chạm cao tối thiểu 44px trên điện thoại (40px từ `md`). Có liên kết "Bỏ qua tới nội dung chính" cho người dùng bàn phím.

## Elevation & Depth

Phẳng theo mặc định. Độ sâu đến từ nền (giấy kem so với giấy trắng) và viền mảnh 1px màu đường kẻ, không từ bóng đổ. Bóng chỉ xuất hiện khi một thứ nổi lên trên nội dung và cần tách khỏi nó: hiện chỉ có vùng mở của menu người dùng.

### Shadow Vocabulary
- **Nổi lên (popover)** (`box-shadow: 0 10px 28px -10px rgba(22, 48, 45, 0.25)`): vùng mở của menu người dùng. Có độ lệch và độ nhòe, màu lấy từ mực xanh rêu chứ không phải đen thuần.

### Named Rules
**Quy tắc Phẳng Theo Mặc Định.** Bề mặt phẳng khi nghỉ. Không thêm bóng cho thẻ, bảng hay nút; chỉ thêm khi một thứ thật sự nổi lên trên nội dung.

## Shapes

Bo góc vừa phải, thân thiện nhưng nghiêm túc: 6px cho nút, ô nhập, mục điều hướng, hộp cảnh báo; 8px cho thẻ, bảng, vùng danh sách, menu mở; hình viên thuốc đầy đủ cho nhãn trạng thái nổi bật và hình tròn cho ảnh đại diện chữ cái. Viền luôn 1px; không dùng viền trái dày để làm điểm nhấn.

## Components

Điềm đạm, rõ ràng: nhãn luôn hiện, trạng thái luôn có chữ, không hiệu ứng thừa.

### Buttons
- **Shape:** bo góc nhẹ (6px), cao 44px trên điện thoại và 40px từ `md`, đệm ngang 16px.
- **Primary:** nền Xanh Thông Sớm, chữ trắng; hover đậm hơn. Khi vô hiệu hóa chuyển sang nền xám trung tính (`#e9e7df`) với chữ mực nhạt, để trông "chưa sẵn sàng" chứ không "hỏng".
- **Secondary:** nền trắng, viền đường kẻ, chữ mực; hover chuyển nền sang giấy ấm.
- **Ghost:** không nền, chữ mực nhạt; hover tô nhẹ đường kẻ nhạt. Dùng cho hành động phụ như "Không phải bạn? Đăng xuất".
- **Caution:** nền Cảnh Báo đặc (`#7a4a00`), chữ trắng (7.48:1); hover dùng Cảnh Báo Đậm (`#5c3600`, chữ trắng 10.59:1); vô hiệu hóa giống Primary (5.62:1). Trên khung xác nhận nền `#fbeed3`, nút đặc tách nền 6.51:1 (hover 9.22:1). Chỉ dành cho nút chốt thao tác khó hoàn tác hoặc ảnh hưởng nhiều người; không dùng Nguy Hiểm (đỏ) vì màu đó dành cho lỗi thật.
- **Nguyên tắc:** nút xác nhận của thao tác khó hoàn tác/ảnh hưởng nhiều người không dùng màu nút chính. Xanh Thông Sớm chỉ cho việc bình thường ("Lưu thay đổi"), để màu nút báo trước mức độ hệ quả.
- **Loading:** nhãn đổi thành "Đang xử lý…", nút khóa và `aria-busy`.

### Inputs / Fields
- **Style:** nền trắng, viền đường kẻ 1px, bo 6px, cao 44px, chữ 16px. Nhãn luôn hiện phía trên (Label), gợi ý hoặc lỗi dưới (Meta).
- **Focus:** vòng 2px màu nhấn, cách ra 2px (dùng chung toàn app qua `:focus-visible`).
- **Error:** viền chuyển đỏ và thông báo ngay dưới bằng chữ đậm, không chỉ dựa vào màu. Hộp lỗi cấp form có biểu tượng cảnh báo + dòng hướng dẫn cách thoát.
- **Password:** có nút hiện/ẩn 44x44px nằm trong ô.

### Navigation
- **Style:** mục cao 44px, chữ Label, bo 6px. Mục thường dùng chữ mực nhạt, hover tô nhẹ; mục đang chọn nền Xanh Thông nhạt, chữ xanh thông đậm.
- **Nhóm:** mục chia ba nhóm theo nghiệp vụ: Hằng ngày (Hôm nay, Lịch sử, Nghỉ phép), Theo dõi (Tổng quan, Nhóm hôm nay, Công việc), Quản trị (Nhân viên, Phòng ban, Lịch & ngày lễ, hai nhật ký). Nhóm không còn mục cho vai trò hiện tại thì ẩn; chỉ còn một nhóm (nhân viên) thì không hiện nhãn nhóm. Nguồn dữ liệu: `components/layout/nav-items.ts` (`NAV_GROUPS`).
- **Desktop (thanh bên):** mỗi nhóm có nhãn chữ thường Meta 600 màu mực nhạt (không viết hoa, không phải kicker), cách trên rõ hơn dưới; nhóm sau cách nhóm trước bằng khoảng trắng. Mỗi nhóm là một danh sách có `aria-labelledby` trỏ tới nhãn.
- **Mobile:** thanh ngang cuộn được dưới header, giữ nguyên chiều cao 44px. Không hiện nhãn nhóm (chỉ còn cho trình đọc màn hình); các nhóm ngăn nhau bằng một vạch đứng mảnh màu đường kẻ.
- **Menu người dùng:** nút cao 44px gồm chữ cái đại diện (từ cuối của họ tên, theo cách gọi tên người Việt), tên và mũi tên; mở ra vùng nổi chứa tên, vai trò, email và nút Đăng xuất. Đóng bằng Escape hoặc bấm ra ngoài.

### Status Labels
- **Quiet:** biểu tượng màu + chữ xám 13px, không nền. Cho trạng thái bình thường lặp ở mọi hàng ("Đang làm việc").
- **Strong:** viên thuốc có nền màu nhạt, chữ và biểu tượng cùng tông. Cho ngoại lệ cần để ý ("Trễ", "Chưa xác nhận · quá hạn", "Ngừng hoạt động").
- **Một nguồn duy nhất:** nhãn trạng thái check-in chỉ vẽ bằng `features/checkins` → `CheckinStatusLabel` ở mọi màn (Nhóm hôm nay, Tổng quan), để cùng một trạng thái luôn cùng chữ, biểu tượng và màu.

### Confirmations, Notices, Filters
- **Xác nhận tại chỗ** (`components/ui/InlineConfirm.tsx`): hộp Cảnh Báo nhạt ngay dưới nút gây ra, nêu hậu quả bằng chữ, nút xác nhận kiểu Caution (mặc định; `confirmVariant="primary"` chỉ khi xác nhận lành tính) + "Giữ nguyên" (Ghost), Escape để đóng, trả focus về nút gốc. Dùng cho thao tác khó hoàn tác hoặc ảnh hưởng nhiều người (vô hiệu hóa, tắt quy tắc nhắc, ngừng dùng lịch, xóa ngày lễ). Không dùng modal.
- **Thông báo thành công** (`components/ui/SuccessNotice.tsx`): một kiểu duy nhất, `role="status"`, nền Thành Công nhạt + biểu tượng.
- **Bộ lọc khoảng ngày** (`components/ui/DateRangeFilter.tsx`): nút chọn nhanh có trạng thái đang chọn (`aria-pressed`) + hai ô ngày, lỗi ngay tại ô. Trên điện thoại, cụm bộ lọc dài thu sau nút "Bộ lọc (n)".
- **Nút chính của trang** nằm ở phần `actions` của `PageHeader` (căn phải trên màn rộng).

### Lists and Tables
- **Table (từ `md`):** một khung bo 8px, viền mảnh, tiêu đề cột Meta 600 trên nền giấy ấm nhạt, hàng phân cách bằng đường kẻ, hover tô giấy ấm nhạt.
- **Rows (dưới `md`):** một danh sách trong một khung duy nhất, các hàng phân cách bằng đường kẻ (không phải thẻ lồng thẻ). Mỗi hàng: họ tên (đậm), mã · vai trò, email, trạng thái ghim bên phải.
- **Empty:** khung viền đứt, một dòng giải thích cụ thể và hành động tiếp theo ("Xóa bộ lọc").

### Brand Mark
Hình vuông bo 7/28 màu nhấn chứa nửa mặt trời trên đường chân trời (nét trắng 2px). Tạm thời, cùng tên "EDTMS"; thay ở `components/layout/Brand.tsx` khi công ty chốt thương hiệu.

## Do's and Don'ts

### Do:
- **Do** giữ một màu nhấn (`#1d5f57`) cho thứ người dùng có thể hành động; phần còn lại dùng trung tính ấm.
- **Do** truyền đạt mọi trạng thái bằng biểu tượng + chữ + màu; để trạng thái bình thường im lặng và làm nổi ngoại lệ.
- **Do** đo độ tương phản bằng số khi đổi màu; chữ thường ≥ 4.5:1.
- **Do** giữ vùng chạm ≥ 44px trên điện thoại và nhãn luôn hiện cho mọi trường nhập.
- **Do** dùng danh sách hàng xếp chồng thay cho bảng khi màn hình hẹp, để không cột nào bị cắt.
- **Do** để Đăng xuất ở menu người dùng trên header; chỉ lặp lại ở màn đổi mật khẩu bắt buộc.
- **Do** giữ giọng văn tiếng Việt rõ ràng, nói tên hành động; lỗi nêu vấn đề và cách thoát.

### Don't:
- **Don't** làm giao diện giống template admin SaaS chung chung: không gradient tím-xanh, không thẻ lồng thẻ, không ô biểu tượng trên mọi tiêu đề.
- **Don't** biến công cụ thành ứng dụng gamification: không huy hiệu, điểm số, bảng xếp hạng hay hiệu ứng pháo hoa khi xác nhận.
- **Don't** dùng màu làm kênh duy nhất cho trạng thái.
- **Don't** thêm bóng đổ cho thẻ, bảng hay nút; bóng chỉ dành cho thứ nổi lên trên nội dung.
- **Don't** thêm họ phông thứ hai hay tải phông từ dịch vụ bên ngoài lúc chạy.
- **Don't** dùng viền trái dày làm điểm nhấn, chữ gradient, hay nhãn nhỏ viết hoa phía trên tiêu đề.
