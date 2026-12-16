# Hub STLab GoEdu – dùng chung cả 3 cấp

Tuan chốt 2026-12-14: **1 hub cho cấp 1 (mẫu giáo), cấp 2 (Essential), cấp 3 (Prime)**. Các cấp chỉ khác khối ngoại vi, bài học, chế độ app.
Tổng quan dự án, câu hỏi chờ: `../README.md`. Bảng khe: `../CLAUDE.md`.

## An toàn
Pin Li-ion 2S bên trong: BMS + cầu chì sau P+, sạc qua mạch sạc 2S (không cắm adapter thẳng), sạc có người trông, không qua đêm. Mạch sạc + BMS **không cân bằng cell**.
Cổng RJ45 chỉ cắm khối STLab, không cắm ổ mạng/PoE.

## Thư mục
- `solidcraft/build_hub.py` + `hub-params.json` (số riêng; số gạch chung ở `../level-1-preschool/solidcraft/brick-system.json`), `render_hub.py` (ảnh Blender).
  Lệnh: `python hub/solidcraft/build_hub.py` (~15 ph) → PASS/FAIL.
- `print/print-hub.yaml` → `print/plates-hub/` (v0.2, 2026-12-16 – 3 bàn 4 giờ 35 ph 140,0 g: khay 102 ph 47,2 g · tầng mạch 101 ph 62,5 g · nắp 72 ph 30,3 g; **chưa in – chờ bàn thử vòng 2 đạt**; khay WARN sàn bắc cầu z 2,4 – không cần tô support).
- `design/hub-v0.1.png` – ảnh Tuan duyệt 2026-12-09.

## Trạng thái
- **v0.1** (2026-12-09): 2 tầng 14×10 núm = 111,8 × 79,8 × 60,8 mm; khay: 2×18650 + BMS, mạch sạc USB-C, 2 cổng RJ45 hông, khoang loa + gyro;
  tầng mạch: DevKit ESP32-S3, 2 cổng RJ45 sau, 2 module L9110, nút nguồn inox Ø12 tự khóa; nắp: ma trận 5×5 + nút Chạy/Chọn Ø12.
- **v0.2** (2026-12-16, Tuan đồng ý **16×10 núm** = 127,8 × 79,8 × 60,8 vì 14×10 không chứa đủ linh kiện thật):
  khay: 2 cell giữa trước + BMS, **2 L9110S khay phẳng ở 2 góc trước** (4 trụ Ø1,5 vít nhọn), sạc CN3302 35,6 giữa vách sau, 2 cổng RJ45 hông, khoang loa sau trái;
  tầng mạch: **ESP32-D** góc trước trái (bo úp, chân hướng lên), **LM2596S** góc trước phải (2 trụ Ø1,5), 2 cổng RJ45 sau, nút nguồn vách phải;
  nắp: ma trận 5×5 + nút Chạy/Chọn dời ra (±53,5; 2,5). Bỏ khoang gyro (ESP32-D hết chân I2C).
  Vít khay trước dời (±48; −32) → (±24; 8) vì góc trước là L9110S → **mặt trước khay chỉ giữ bằng gờ–rãnh** (TODO in thử, hở thì thêm lẫy).
- Firmware: `../firmware/brain/` (tên cũ) đang là bản 2 cổng → mở rộng 4 cổng + ma trận + nút cùng giao thức hub mới. Sơ đồ dây `../hardware/brain-wiring.yaml` – TODO bản 4 cổng.
- **Bàn in thử lắp – vòng 2** (2026-12-16, Tuan báo vòng 1): `print/plates-testing-hub-fit/print-testing-hub-fit.3mf`
  - 1 bàn **p0-hub-fit-v2** (36 ph, 14,2 g) – 5 mẫu: khay ESP32-D 29 × 55 (bo úp, chân hướng lên, nút EN/BOOT 3,6 cách sàn 0,5); RJ45 quay về ô 34 × 28 + gờ kê 3,0 + 4 trụ lỗ Ø1,5 vít nhọn; mạch sạc gờ kê +1 mm (3,0); LM2596S lỗ trụ Ø1,5 vít nhọn; **L9110S khay phẳng** 29 × 22 (gờ kê góc 2,7 cho chân hàn, 4 trụ Ø5 lỗ Ø1,5 ở tâm lỗ bo cách mép 2,5 × 6, 2 đầu hở).
  - Đã ĐẠT vòng 1 (Tuan 2026-12-16): khay 2 cell 18650, nút Ø12, gờ–rãnh A/B → không in lại (STL → backup/20261216-mau-thu-hub-dat).

## Câu hỏi chờ Tuan
- ~~Vít LM2596S / trụ RJ45~~ → Tuan 2026-12-16: vít NHỌN tự tạo ren, lỗ trụ Ø1,5 cho cả LM2596S và RJ45.
- L9110S: ~~lỗ~~ tâm cách mép 2,5 × 6 (Tuan 2026-12-16; hiểu 2,5 từ cạnh 29, 6 từ cạnh 22 – in thử kiểm). Chân hàn chừa 2,7 (Tuan).
- ~~Đổi sang ESP32-D?~~ → **Tuan chốt 2026-12-16: hub dùng ESP32-DevKitC V4 (WROOM-32D)** (có sẵn nhiều). Khay theo bản vẽ Espressif + Tuan đo 29 × 55 × 14; bo úp, chân hướng lên (cắm Dupont / hàn dây / không chân đều được). I2C gyro chưa có chân (hết chân an toàn).
- ~~Nút EN/BOOT~~ → 3,6 (Tuan 2026-12-16), chừa 4,1. ~~Đầu USB treo~~ → Tuan: cổng hàn sát PCB, không cần cột đỡ.
