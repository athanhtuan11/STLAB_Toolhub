# block-coding-car

Xe robot cho bé **lớp 1**: kéo thả khối lệnh bằng hình (Tiến, Lùi, Quay trái/phải, Lặp, Âm thanh, Đèn) trên máy tính,
xem xe ảo chạy thử trên lưới ô, rồi bấm **Chạy xe thật** – xe ESP32-S3 đi đúng từng ô 150 mm trên thảm.

- Phần cứng: ESP32-S3 N16R8 DevKit, 2 × 28BYJ-48 + ULN2003, buck-boost 5 V, WS2812 (mắt) + 74AHCT125, MAX98357A + loa, nút Dừng, 4 × AA NiMH.
- Kết nối: Wi-Fi lab; mở trình duyệt Chrome/Edge vào `robot-<màu>.local`. Không cài phần mềm, không tài khoản.

## An toàn
- **Không cấp pin thẳng vào chân 5V của ESP32** (LDO chịu tối đa 5,5 V) – luôn qua mạch buck-boost 5 V. Không cắm USB khi công tắc pin đang bật.
- Không Li-ion: 4 × AA NiMH trong hộp pin vặn vít. Không chi tiết nhỏ tháo rời; bánh giấu trong thân.
- Motor + ULN2003 có thể ấm khi chạy lâu – firmware nhả cuộn khi dừng; `TODO` đo nhiệt độ (°C) sau 10 phút chạy.

## Giai đoạn
0. Giao diện – **xong**: dáng A Xe hộp mặt cười + app U1 (`design/contact-sheet.png`)
1. Phần cứng giấy – **xong** (`hardware/BOM.md`, `hardware/wiring.yaml`) · (BOM, wiring, parts-library) 
2. Firmware – **v0.1 PASS** (chưa thử mạch): `firmware/car/` – build ESP-IDF, OTA, AP dự phòng
3. App kéo thả + xe ảo – **v0.1 PASS**: `app/` – nhúng vào flash xe; ảnh duyệt `app/review/`
   Đặc tả chung app ↔ xe: `../stlab-goedu/protocol/PROTOCOL.md` + 33 ca `golden.json` (cả 2 gate so cùng bộ ca)
4. CAD + in – **v1 PASS, chờ in thử**: `solidcraft/car.sc` (Tuan mở đo), bàn in `print/plates/p1…p6/*.3mf` (~223 g, ~7,3 giờ) · 5. Bài học + GUIDE + Toolhub

## Bản mẫu giáo → dự án riêng STLab GoEdu (2026-12-06)
Phần mẫu giáo (hệ gạch, khối, bộ não, app máy tính bảng, giao thức v2/v3, giáo án) đã chuyển sang [`../stlab-goedu/`](../stlab-goedu/README.md).
Giao thức xe (v1) giờ nằm ở `../stlab-goedu/protocol/` (`PROTOCOL.md` mục 1–5, `golden.json`, `make_golden.py`) – gate xe đọc từ đó.

## Câu hỏi chờ Tuan
- (không có – câu hỏi bản mẫu giáo chuyển sang `../stlab-goedu/README.md`)

## Lịch sử sửa
- 2026-12-06: tách bản mẫu giáo sang `maker/stlab-goedu`; protocol chuyển theo, gate xe sửa đường dẫn (app 47/47, firmware car 45/45 PASS).
- 2026-11-16: tạo dự án, chốt S3 N16R8 + 28BYJ-48 + Wi-Fi lab, dùng chung thân xe với card-coding-robot.
- 2026-11-16: bước 0 – 3 dáng xe (Blender), 3 mockup app, cmf, contact-sheet; báo cáo docs/research-notes/education/block-coding-car-curriculum.md.
- 2026-11-16: Tuan chọn dáng A + bố cục U1 + bộ khối rút gọn; nút Dừng luôn đỏ.
- 2026-11-16: giai đoạn 1 – BOM, sơ đồ dây (GPIO tránh PSRAM/strapping/USB), nguồn qua buck-boost 5 V, thêm 28BYJ-48 + ULN2003 vào parts-library.
- 2026-11-16: giai đoạn 2 + 3 song song – PROTOCOL.md + golden 33 ca; firmware v0.1 (stepper dốc tốc, nhả cuộn, nút Dừng, pin, mắt, loa ≤ 30 %, Wi-Fi/AP, OTA) gate 45/45 + build; app v0.1 bố cục U1 gate 47/47, 18 KB gzip.
- 2026-11-16: GĐ4 CAD v1 thân xe A (SolidCraft) – trục bánh qua tâm, vết 58 mm → steps_90 đổi 1698 → 1231 (PROTOCOL + firmware); hộp 4×AA nắp vít đứng sau trục; chân trượt rời bắt vít từ trong (không bi rời); nút Dừng = switch MX + mũ đỏ có gờ; gate 10/10 (quay ≤ 68,4 mm, góc lật 39°, 364 g), 6 bàn in PASS không support.
