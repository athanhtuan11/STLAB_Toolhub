# Hub STLab GoEdu – dùng chung cả 3 cấp

Tuan chốt 2026-12-14: **1 hub cho cấp 1 (mẫu giáo), cấp 2 (Essential), cấp 3 (Prime)**. Các cấp chỉ khác khối ngoại vi, bài học, chế độ app.
Tổng quan dự án, câu hỏi chờ: `../README.md`. Bảng khe: `../CLAUDE.md`.

## An toàn
Pin Li-ion 2S bên trong: BMS + cầu chì sau P+, sạc qua mạch sạc 2S (không cắm adapter thẳng), sạc có người trông, không qua đêm. Mạch sạc + BMS **không cân bằng cell**.
Cổng RJ45 chỉ cắm khối STLab, không cắm ổ mạng/PoE.

## Thư mục
- `solidcraft/build_hub.py` + `hub-params.json` (số riêng; số gạch chung ở `../level-1-preschool/solidcraft/brick-system.json`), `render_hub.py` (ảnh Blender).
  Lệnh: `python hub/solidcraft/build_hub.py` (~15 ph) → PASS/FAIL.
- `print/print-hub.yaml` → `print/plates-hub/` (3 bàn: khay 87 ph 41,4 g · tầng mạch 96 ph 56,9 g · nắp 64 ph 26,4 g; khay WARN sàn bắc cầu z 2,4 – không cần tô support).
- `design/hub-v0.1.png` – ảnh Tuan duyệt 2026-12-09.

## Trạng thái
- **v0.1** (2026-12-09): 2 tầng 14×10 núm = 111,8 × 79,8 × 60,8 mm; khay: 2×18650 + BMS, mạch sạc USB-C, 2 cổng RJ45 hông, khoang loa + gyro;
  tầng mạch: DevKit ESP32-S3, 2 cổng RJ45 sau, 2 module L9110, nút nguồn inox Ø12 tự khóa; nắp: ma trận 5×5 + nút Chạy/Chọn Ø12.
- **Tiếp theo – v0.2 số thật** (linh kiện đã đo cho bộ não cũ 2026-12-12): mạch sạc CN3302 35,6 × 17 × 4,1, L9110S 28 × 22 × 14,2, cell Ø17,3 × 65,3 (xốp 4 mm),
  dây hàn thay Dupont, jack RJ45 14,4 + trụ vít M2.5 giữ bo. Sau đó bàn in thử lắp riêng cho hub.
- Firmware: `../firmware/brain/` (tên cũ) đang là bản 2 cổng → mở rộng 4 cổng + ma trận + nút cùng giao thức hub mới. Sơ đồ dây `../hardware/brain-wiring.yaml` – TODO bản 4 cổng.
