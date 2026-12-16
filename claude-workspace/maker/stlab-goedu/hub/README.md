# Hub STLab GoEdu – dùng chung cả 3 cấp

Tuan chốt 2026-12-14: **1 hub cho cấp 1 (mẫu giáo), cấp 2 (Essential), cấp 3 (Prime)**. Các cấp chỉ khác khối ngoại vi, bài học, chế độ app.
Tổng quan dự án, câu hỏi chờ: `../README.md`. Bảng khe: `../CLAUDE.md`.

## An toàn
Pin Li-ion 2S bên trong: BMS + cầu chì sau P+, sạc qua mạch sạc 2S (không cắm adapter thẳng), sạc có người trông, không qua đêm. Mạch sạc + BMS **không cân bằng cell**.
Cổng RJ45 chỉ cắm khối STLab, không cắm ổ mạng/PoE.

## Thư mục
- `solidcraft/build_hub.py` + `hub-params.json` (số riêng; số gạch chung ở `../level-1-preschool/solidcraft/brick-system.json`), `render_hub.py` (ảnh Blender).
  Lệnh: `python hub/solidcraft/build_hub.py` (~3 ph, 2026-12-16: va chạm bằng giao khối `collide.py`, trước ~15 ph + hết RAM) → PASS/FAIL; `--checks-only [-v]` vài giây.
- `print/print-hub.yaml` → `print/plates-hub/` (v0.2, 2026-12-16 – 3 bàn **4 giờ 36 ph, 140,6 g**: khay 102 ph 47,4 g · tầng mạch 102 ph 62,9 g · nắp 72 ph 30,3 g; **dựng lại sau vòng 4 ĐẠT – SẴN SÀNG IN**; khay WARN sàn bắc cầu z 2,4 – không cần tô support).
- `design/hub-v0.1.png` – ảnh Tuan duyệt 2026-12-09.

## Trạng thái
- **v0.1** (2026-12-09): 2 tầng 14×10 núm = 111,8 × 79,8 × 60,8 mm; khay: 2×18650 + BMS, mạch sạc USB-C, 2 cổng RJ45 hông, khoang loa + gyro;
  tầng mạch: DevKit ESP32-S3, 2 cổng RJ45 sau, 2 module L9110, nút nguồn inox Ø12 tự khóa; nắp: ma trận 5×5 + nút Chạy/Chọn Ø12.
- **v0.2** (2026-12-16, Tuan đồng ý **16×10 núm** = 127,8 × 79,8 × 60,8 vì 14×10 không chứa đủ linh kiện thật):
  khay: 2 cell giữa trước + BMS, **2 L9110S khay phẳng ở 2 góc trước** (4 trụ Ø1,5 vít nhọn), sạc CN3302 35,6 giữa vách sau, 2 cổng RJ45 hông, khoang loa sau trái;
  tầng mạch: **ESP32-D** góc trước trái (bo úp, chân hướng lên), **LM2596S** góc trước phải (2 trụ Ø1,5), 2 cổng RJ45 sau, nút nguồn vách phải;
  nắp: ma trận 5×5 + nút Chạy/Chọn dời ra (±53,5; 2,5). Bỏ khoang gyro (ESP32-D hết chân I2C).
  Vòng 3: khay L9110S rộng 24 → tâm (±48,1; −22,9) → (±48,6; −15,4) (chừa dây trước hàng chân) (giữ khe 0,5 tới cell, vành ngoài nhập vách). Vít khay trước dời (±48; −32) → (±24; 8) vì góc trước là L9110S → **mặt trước khay chỉ giữ bằng gờ–rãnh** (TODO in thử, hở thì thêm lẫy).
- Firmware: `../firmware/brain/` (tên cũ) đang là bản 2 cổng → mở rộng 4 cổng + ma trận + nút cùng giao thức hub mới. Sơ đồ dây `../hardware/brain-wiring.yaml` – TODO bản 4 cổng.
- **VÒNG 4 ĐẠT** (Tuan 2026-12-16): sạc OK (dịch tâm lỗ vít vào trong 0,5 → cách cạnh dài 2,7, không in lại), LM2596S OK, L9110S OK → **hết bàn thử hub**; dựng đủ + cắt lớp hub.
- **Bàn in thử lắp – vòng 4** (2026-12-16, Tuan báo vòng 3: **ESP32-D ĐẠT**; L9110S lỏng → khay ngoài 26,8 → 25,3 (ô 22,5); sạc khay tốt, thêm 2 trụ vít
  2 lỗ ốc đầu BAT (cách cạnh BAT + cạnh dài 2,2); LM2596S 2 trụ vào giữa 1 mm → x ±7,5): `print/plates-testing-hub-fit/print-testing-hub-fit.3mf` –
  1 bàn **p0-hub-fit-v4** **21 ph, 6,7 g**, 3 mẫu (fit-charger, fit-buck, fit-l9110). Hình duyệt kích thước: `tools/parts-library/images/{cn3302-2s-usbc,lm2596s-buck,l9110s-2ch}/20261216-dim.png`.
  Bản vòng 3 → `backup/20261216-hub-fit-v3/`. Hub đầy đủ: chỉ kiểm nhanh 165/165 PASS – dựng đủ + cắt lớp lại khi vòng 4 đạt.
- **Bàn in thử lắp – vòng 3** (2026-12-16, Tuan báo vòng 2): `print/plates-testing-hub-fit/print-testing-hub-fit.3mf` – 1 bàn **p0-hub-fit-v3** (28 ph, 10,4 g, lớp 0,20 vì lẫy cần cao độ chính xác), 4 mẫu:
  sạc CN3302 ô rộng **18** (+1); L9110S ô rộng **24** (+1); **sửa lỗ theo ảnh Tuan** (2 cặp ngang ở 2 đầu: cặp A đầu hàng chân 6, cặp B đầu cục vít 9,5; cả 4 lỗ cách cạnh dài **2,6**, thẳng hàng dọc), hình duyệt kích thước `tools/parts-library/images/l9110s-2ch/20261216-dim.png`; LM2596S **21 × 44** (+1/+2), trụ vít kéo ra (±8,5; ±15);
  **ESP32-D có cơ chế giữ**: mỏ chặn cố định đè lên mép anten 0,9 + 2 lẫy bấm đầu USB (tay 0,8, mỏ 0,9, dốc dẫn 1,4; tránh hàng chân và đầu micro-USB).
  Lắp: nghiêng bo, luồn đầu anten dưới mỏ, ấn đầu USB xuống tới khi lẫy bật. Tháo: đẩy bo về phía anten, gạt 2 lẫy ra.
  Báo: lọt / chặt / lỏng từng mẫu; ESP32-D có giữ chắc, tháo ra được không, lẫy có gãy không.
  - Vòng 2 đạt: **mạch RJ45** (34 × 28, gờ kê 3,0, lỗ trụ Ø1,5) → bỏ khỏi bàn (STL + bàn v2 → `backup/20261216-hub-fit-v2/`).
- Bàn in thử lắp – vòng 2 (2026-12-16, đã in):
  - 1 bàn **p0-hub-fit-v2** (36 ph, 14,2 g) – 5 mẫu: khay ESP32-D 29 × 55 (bo úp, chân hướng lên, nút EN/BOOT 3,6 cách sàn 0,5); RJ45 quay về ô 34 × 28 + gờ kê 3,0 + 4 trụ lỗ Ø1,5 vít nhọn; mạch sạc gờ kê +1 mm (3,0); LM2596S lỗ trụ Ø1,5 vít nhọn; **L9110S khay phẳng** 29 × 22 (gờ kê góc 2,7 cho chân hàn, 4 trụ Ø5 lỗ Ø1,5 ở tâm lỗ bo cách mép 2,5 × 6, 2 đầu hở).
  - Đã ĐẠT vòng 1 (Tuan 2026-12-16): khay 2 cell 18650, nút Ø12, gờ–rãnh A/B → không in lại (STL → backup/20261216-mau-thu-hub-dat).

## Câu hỏi chờ Tuan
- ~~Vòng 4 xác nhận hình kích thước~~ → Tuan 2026-12-16: (1) LM2596S dời theo **chiều rộng** – đúng; (2) lỗ ốc sạc ở **2 góc đầu BAT** – đúng. **In bàn thử vòng 4.**
- ~~ESP32-D giữ bo~~ → **vòng 3 ĐẠT** (Tuan 2026-12-16). **ESP32-D cổng Type-C**: cửa sổ vách trái khoét theo đầu cắm dây ~12,4 × 6,5 (cỡ thường gặp). Cần đo: (1) đầu nhựa dây Type-C anh hay dùng rộng × dày bao nhiêu; (2) cổng có nằm giữa cạnh ngắn của bo không; (3) mặt cổng lồi ra khỏi mép PCB bao nhiêu mm.
- ~~L9110S hàng chân sát vách trước 0,3~~ → Tuan "theo bạn" 2026-12-16: **lùi 2 khay vào 7,5** (tâm y −22,9 → −15,4): trước hàng chân còn 7,8 cho dây, cục vít (lòi ~1, TODO đo) cách ô cổng hông 0,7.
- ~~Vít LM2596S / trụ RJ45~~ → Tuan 2026-12-16: vít NHỌN tự tạo ren, lỗ trụ Ø1,5 cho cả LM2596S và RJ45.
- ~~L9110S lỗ~~ → 6 từ cạnh hàng chân, 9,5 từ cạnh cục vít, 2,6 từ 2 cạnh dài (Tuan 2026-12-16); ô 22,5 (vòng 3). Chân hàn chừa 2,7 (Tuan).
- ~~Đổi sang ESP32-D?~~ → **Tuan chốt 2026-12-16: hub dùng ESP32-DevKitC V4 (WROOM-32D)** (có sẵn nhiều). Khay theo bản vẽ Espressif + Tuan đo 29 × 55 × 14; bo úp, chân hướng lên (cắm Dupont / hàn dây / không chân đều được). I2C gyro chưa có chân (hết chân an toàn).
- ~~Nút EN/BOOT~~ → 3,6 (Tuan 2026-12-16), chừa 4,1. ~~Đầu USB treo~~ → Tuan: cổng hàn sát PCB, không cần cột đỡ.
