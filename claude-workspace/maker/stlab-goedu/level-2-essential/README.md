# Cấp 2 – STLab SPIKE Essential (6–10 tuổi) – STLab GoEdu

Tham khảo cách dạy của SPIKE Essential: hub có pin sạc bên trong, 4 cổng RJ45, ma trận đèn 5×5, loa, gyro; motor có encoder,
cảm biến màu / khoảng cách / chạm; thêm chi tiết Technic in 3D (thanh, chốt, trục). Lập trình khối hình + khối chữ.
Thiết kế STLab riêng – không chép dáng/tên/logo LEGO. Tổng quan + câu hỏi chờ Tuan: `../README.md`.

## Thư mục
- `design/` – bước 0: `brief.md`, `concepts/`, `contact-sheet.png`, `design-spec.md`, script `make_levela.py` (Blender) + `compose.py`.
- **Hub dùng chung mọi cấp → `../hub/`** (Tuan 2026-12-14; lịch sử hub v0.1 bên dưới giữ để tra).
- `solidcraft/` – khối motor cấp 2 (motor TT, 2 đầu ra chữ thập + bánh Ø50): `build_motor2_block.py` + `motor2-block-params.json` (~20 ph, gate va chạm bằng điểm mẫu), `print/print-essential-motor2.yaml`.
  Bộ Technic: `build_technic.py` + `technic-params.json`. `print/print-essential-technic*.yaml`. Chưa có `lessons/`. Hệ gạch dùng chung: `../level-1-preschool/solidcraft/brick_lib.py` + `brick-system.json`.

## Trạng thái
- 2026-12-14: **9 bài học** `lessons/lessons.json` (giáo án in: `python lessons/make_lessons_md.py` → `lessons/LESSONS.md`; app Cấp 2 → Bài học đọc cùng file). Ảnh lắp: TODO khi có mô hình in thật.
- 2026-12-14: **bộ Technic in 3D v0.1** (làm trong lúc chờ linh kiện – không cần điện tử): `solidcraft/build_technic.py` + `technic-params.json`, gate 20/20 PASS (~15 s).
  Thanh lỗ 1×3/5/7/9 (dày 7,8, lỗ Ø4,92 + bậc Ø6,1 sâu 0,9 hai mặt), thanh 3 đầu chữ thập, **chốt bấm** 2 đầu in nằm (Ø4,6 vát 2 mặt 3,8, gờ giữa Ø5,6, ngạnh Ø5,84 + khe xẻ 2,6 – số DDWMAKER),
  **trục chữ thập** 3/5/7 (Ø4,6, cạnh 1,8, in nằm), bạc chặn Ø7,4 × 3,8, **bánh răng module 1** 12/20/36 răng (12+20 = 2 lỗ, 12+36 = 3 lỗ; bánh 36 có 4 lỗ chốt cách tâm 8 làm tay quay), gạch 1×4 / 1×6 lỗ hông (lỗ giọt nước, in đứng).
  **In TRƯỚC bàn thử khe** `print/plates-essential-technic-fit/` (1 bàn, 47 ph, 9,7 g, 100 % infill): 2 thanh đo lỗ tròn 4,82–5,12 (số rãnh dưới lỗ = cỡ 1–4), thanh lỗ chữ thập 4,7–5,0, 3 chốt Ø4,5/4,6/4,7 (số chấm), 3 trục Ø4,5/4,6/4,7 (số khía), bánh 12 + 20, gạch 1×4.
  Bộ kit 63 chi tiết `print/plates-essential-technic/` (2 bàn: thanh + bánh + gạch trắng 188 ph 40,0 g; chốt + trục + bạc xanh 100 % infill 44 ph 9,5 g) – **chờ kết quả bàn thử**, đổi số trong `technic-params.json` rồi dựng lại.
- 2026-12-09: **hub v0.1 – gate PASS** (`design/hub-v0.1.png`). Ruột không vừa dáng C 12×8 → Tuan chọn **giữ linh kiện, hub to**: chồng 2 tầng như bộ não cấp 1,
  **14×10 núm = 111,8 × 79,8 × 60,8 mm**. Khay: 2×18650 + BMS (nửa trước), mạch sạc USB-C (giữa vách sau), **2 cổng RJ45 hông**, khoang loa (góc trước phải, 6 lỗ thoát âm đáy) + gyro (góc trước trái).
  Tầng mạch: **2 cổng RJ45 vách sau**, DevKit ESP32-S3 nửa trước (micro-USB ra vách trái), 2 module L9110 30 × 20 cắm đứng (4 kênh motor, 0,8 A/kênh), **nút nguồn inox Ø12 tự khóa vách phải** (Tuan 2026-12-09: đồng bộ Ø12, bỏ Ø16).
  Nắp: ma trận 5×5 (ô giữ chỗ) góc trước phải, **nút Chạy (phải) + Chọn (trái) inox Ø12 nhấn nhả LED 3–6 V**. 3 vít nắp từ dưới sàn tầng mạch, 4 vít khay từ đáy.
  Cắt lớp: khay 89 ph 42,2 g (WARN sàn bắc cầu giữa ống váy z 2,4 – như bộ não cấp 1, **không cần tô support**), tầng mạch 97 ph 57,7 g, nắp 64 ph 26,4 g → **4 giờ 10 ph, 126,3 g**.
  Bỏ dáng bậc thang (không còn chỗ cho mặt dốc); 4 cổng thành 2 sau + 2 hông (mạch 34×28 không xếp 4 cái 1 hàng).
- 2026-12-09: **Tuan duyệt bước 0** – hub **C "Bậc thang"**, motor **TT + đĩa encoder** (khối motor có thể lên 4 tầng), app **B "Hub ở giữa"**, kết nối **Wi-Fi**.
- 2026-12-06: **bước 0 xong – chờ Tuan chọn dáng hub** (A Phiên ngang 12×8 / B Khối vuông 10×10 / **C Bậc thang 12×8 – khuyến nghị**),
  cùng khối motor encoder (xanh dương, 8×4 núm), cảm biến màu (cam, 6×4) và cảm biến khoảng cách (cam, 8×4). 4 câu cần quyết: `../README.md` mục "Câu hỏi chờ Tuan".
- TODO (từ `design-spec.md`): in thử lỗ chốt Technic Ø4,92 PETG; chọn module màu / khoảng cách / loa / nút nguồn; khoang motor 40×24×24 có thể cần khối 4 tầng;
  jack 4 cổng bước 24 mm có đủ chỗ cho mạch 34×28 không; mặt dốc 45° (dáng C) kiểm printability.
- 2026-12-06: **bước 0 app cấp 2 xong** (`design/app-brief.md` → `ui-mockups/` 3 bố cục × 5 màn, `app-contact-sheet.png`, `app-design-spec.md`; khuyến nghị B "Hub ở giữa").
  Chưa vẽ: màn chọn cấp/hub, trạng thái lỗi (cổng trống, mất kết nối, pin yếu, motor kẹt). Giao thức hub cấp 2 chưa có → làm sau khi Tuan chọn.
