# Design spec – app cấp 2 (STLab GoEdu, 6–10 tuổi), bước 0 "Giao diện"

Ngày 2026-12-06. Brief: `app-brief.md`. Ảnh duyệt: `app-contact-sheet.png` (1200 px) + `ui-mockups/app-{A,B,C}-{1..5}-*.png` (1366×1024).
Dựng lại: `python make_app_mockups.py [A|B|C]` (HTML/CSS + SVG tự vẽ, chụp Chrome headless → `_app-html/`, `ui-mockups/`) rồi `python compose_app.py`.
Ảnh là **phác** (chưa có code app). Dáng hub trong ảnh là hình phác chung, chưa theo phương án A/B/C của hub (chờ Tuan chọn).

## 1. Khuyến nghị
**B "Hub ở giữa"**, dự phòng **C "Kho dưới, nối tiếp cấp 1"**.
- Điểm khó nhất của cấp 2 là bé hiểu "khối này điều khiển cổng nào" (4 cổng ▲ ★ ● ■, tự nhận khối). B giữ hình hub + 4 cổng
  ngay trên màn soạn, chạm cổng để xem số đo / thử motor – nối thẳng mô hình thật với chương trình.
- Chỗ chật (hub ~190 px) bù bằng kho khối nằm ngang ở đáy, nút Chạy/Dừng bên phải. Chương trình mẫu (9 khối chữ lồng 3 mức) vẫn vừa màn.
- C nếu muốn tiến độ nhanh/ít rủi ro: cùng bố cục app cấp 1 nên tái dùng code nhiều nhất. A chỉ chọn nếu muốn kho khối cố định bên trái.

| PA | Ưu | Nhược |
|---|---|---|
| A Xưởng ngang | Kho trái + nền rộng, dễ đọc; thấy cổng suốt lúc soạn | Kho tốn 292 px; cổng chỉ là hàng chip, chưa gắn hub |
| B Hub ở giữa | Gắn khối với cổng rõ nhất; thiết bị/ma trận cùng hình hub | Hub chiếm chiều cao; chương trình dài phải cuộn; khối chữ chật nhất |
| C Kho dưới | Giống app cấp 1, lên cấp không bỡ ngỡ; nền soạn lớn; dễ code | Thanh trên đông; khối chữ phải đổi kho sang cột trái (2 bố cục); ít "hub" |

## 2. Thành phần dùng chung (cả A/B/C)
- **Khổ ngang 1366×1024**, nền sương `#ECF1EF`, thẻ trắng bo 28 px, chữ Segoe UI/system-ui, màu thông `#1E5A45` cho tiêu đề/tab. Vùng chạm ≥ 48 px.
- **Chế độ Hình ↔ Chữ**: nút gạt ở thanh trên (hoặc đầu nền soạn), **cùng một chương trình**, giữ khối đang chọn (viền đen 5 px).
  - Hình: khối 108×158, icon 62, dưới là ô số có nút −/+ (đơn vị chữ nhỏ: độ/vòng/giây/lần/cm), ô màu 4 chấm (chọn màu), "chạm để vẽ" cho ma trận.
  - Chữ: dòng cao 50–62 px, icon 34–40, chữ tiếng Việt có ô số (nền trắng) + ô chọn ▾; ký hiệu cổng chèn ngay trong câu.
  - Lồng nhau: Lặp / Nếu = khối vàng + vạch dọc (hình: khung vàng bao quanh các khối con; chữ: thụt vào 34 px với vạch màu).
- **Màu theo chức năng** (brick-system.json): chuyển động xanh `#2E6FD8`, sự kiện cam `#F28C28`, đèn và âm tím `#8E44AD`, **điều khiển vàng `#F5C400`** (như app cấp 1; icon/chữ trên vàng dùng nâu đen `#2B2200` để đủ tương phản). Khối vàng "bộ não" của hub nên giữ riêng cho hình hub.
- **Cổng**: ▲ đỏ `#E5484D`, ★ tím `#8E44AD`, ● xanh lá `#2E9E57`, ■ xanh `#2E88E8` (như spec hub). Huy hiệu tròn góc phải khối = cổng khối dùng; "hai motor chạy" mang 2 huy hiệu ▲■.
- **Nút Dừng luôn đỏ** `#D1392E`, Chạy xanh lá `#1F9A47`, tròn 122 px (96 px ở PA B), đáy bóng như nút cấp 1.
- **Trạng thái thiết bị**: chấm xanh + tên hub + Wi-Fi + pin %; 4 cổng: huy hiệu cổng + icon khối cắm (nhận qua điện trở ID). Cổng trống hiện viền đứt "chưa cắm" (**chưa vẽ**, xem TODO).
- **Khóa menu giáo viên** góc phải thanh trên (nhấn giữ 1 s như cấp 1).
- **Bài học**: thẻ thử thách = hình mô hình + mục tiêu 1 câu; **sao chỉ báo "đã xong"** (không điểm, không xếp hạng, không so sánh – Tuan 2026-12-04); chưa làm = sao xám.
- Nhận diện STLab: cú xanh thông + chữ STLab ở góc trái (vẽ đơn giản, TODO thay logo chính thức `studio/design/brand/`).
- Không dùng icon/nhân vật/bố cục khối của LEGO hay Scratch; icon vẽ riêng (motor có trục chữ thập + mũi tên cung, xe nhìn từ trên, mắt cảm biến, đồng hồ cát, thước đo, loa, nút bấm, ma trận 5×5).

## 3. Từng màn
| Màn | A | B | C |
|---|---|---|---|
| Soạn | kho cột trái (tab 4 nhóm + khối), nền giữa, Chạy/Dừng phải, dải cổng đáy | dải hub+cổng trên, nền giữa, kho ngang đáy, Chạy/Dừng phải | nền lớn, kho ngang đáy (hình) / cột trái (chữ), cổng thu gọn ở thanh trên |
| Thiết bị | lưới 2×2 thẻ cổng + thẻ hub (pin, gyro, thử đèn/âm) | hình hub lớn + 4 thẻ cổng hàng ngang | 4 hàng to (mỗi cổng 1 hàng) + hàng hub |
| Bài học | lưới 3×2 thẻ, chip lọc nhóm | 1 thử thách lớn (hình + 4 bước + khối cần dùng) + dải thẻ nhỏ | danh sách dọc: hình trái, tiêu đề, sao, nút Bắt đầu/Làm lại |
| Ma trận 5×5 | lưới 660 px + 3 mức sáng + hình có sẵn + nút "Xong, thêm vào chương trình" | lưới + hình hub hiển thị song song | lưới 560 px + bảng bên phải |

Màn thiết bị: motor = đồng hồ góc + độ + vòng + nút ↺/↻ thử + Về 0°; màu = ô màu + chữ ("Đỏ") + 3 thanh RGB; khoảng cách = số cm + thanh + vạch "gần < 10 cm"; mọi thẻ có đồ thị 30 giây gần nhất.

## 4. Đã sửa gì sau khi nhìn ảnh
- Khối hình đẩy dòng "Lặp" ra khỏi nền (bị cắt): thu khối 124 → 108 px, ô số 2 dòng (số lớn + đơn vị nhỏ), "< cm" gom vào dòng đơn vị.
- Huy hiệu cổng trên kho khối bị cắt mép: thêm đệm trên cho vùng kho.
- Thẻ thiết bị trống nửa dưới: thêm đồ thị 30 giây; PA B rút nút (↺ Thử / Thử ↻) để khỏi xuống dòng; PA C thêm đồ thị vào hàng.
- PA B: thanh trên bị rớt dòng ("Thiết bị", "Hub A-07") → nowrap, ẩn nhãn cấp; hub thu nhỏ, kho đáy thấp hơn ở chế độ chữ để 9 dòng vừa màn. PA C: thanh trên tràn (mất nút Nhà) → ẩn chữ logo, Wi-Fi, khóa.
- Ma trận B: bỏ dải hub lặp ở trên, đưa hub sang thẻ phải; lưới to hơn (A 660 px, B 560 px).
- Bài học B: thêm "Khối cần dùng" để vùng phải đỡ trống.
- Kiểm bằng mắt: chữ Việt có dấu (ă, â, ê, ô, ơ, ư, ạ, ỉ, ỡ…) hiển thị đúng ở mọi màn.

## 5. Cần quyết (Tuan)
1. Chọn phương án app: **B** (khuyến nghị) / C / A.
2. Kết nối hub cấp 2: Wi-Fi như cấp 1 hay BLE? (ảnh dùng biểu tượng Wi-Fi). Phiên chính chốt cùng giao thức.
3. Số nút hub: "Chạy / Chọn" chưa chốt – ảnh đang dùng "Khi nhấn nút Chạy" (nếu chỉ 1 nút lập trình được thì bỏ ô chọn ▾).
4. Khối **điều khiển** dùng màu vàng như cấp 1 (đã theo trục cấp 1); đổi sang màu khác (xanh lục lam?) nếu muốn tách khỏi "bộ não" vàng của hub.
5. Một app chung cho cấp 1 và 2 (chọn cấp khi mở) – mockup chỉ vẽ cấp 2; màn chọn cấp chưa vẽ.

## 6. TODO / chưa vẽ
- Cổng chưa cắm / cắm sai khối, mất kết nối, pin yếu, lỗi motor kẹt.
- Màn chọn cấp (1/2) và màn "chọn hub" (nhiều hub trong lớp).
- Khối ngoài mẫu: dừng motor, ngược chiều/tốc độ, biến số, khi nghiêng (gyro), phát nhạc theo nốt.
- Hình hub phác – thay bằng ảnh render dáng đã chọn; hình mô hình bài học là phác 2D, thay ảnh thật khi có mô hình.
- Thay logo cú bằng bản chính thức; giao thức thiết bị/tự nhận khối qua điện trở ID (`protocol/`) chưa có phiên bản cấp 2.
- Chỉ phác tiếng Việt; chưa có bản có giọng đọc / đọc chữ cho bé 6 tuổi.
