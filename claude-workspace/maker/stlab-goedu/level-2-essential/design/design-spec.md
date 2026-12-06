# Design spec – STLab GoEdu cấp A (bé 6–10 tuổi), bước 0 "Giao diện"

Ngày 2026-12-06. Ảnh duyệt: `contact-sheet.png`, `concepts/hub-A|B|C.png`, `motor-encoder.png`, `sensor-color.png`, `sensor-distance.png`.
Dựng lại ảnh: `make_levela.py` (Blender bpy, chạy nền) + `compose.py` (ghép PNG). Ảnh là phác dáng, **chưa vẽ ruột** (pin, mạch).

## 1. Khuyến nghị
**Hub C "Bậc thang"**, dự phòng **A "Phiên ngang"**.
- C đẹp và dễ dùng nhất cho bé: mặt dốc 45° đưa ma trận 5×5 + 3 nút lên tầm mắt, 4 cổng 1 hàng phía sau có hình + màu.
- C và A **cùng đế 12×8 núm (95,8 × 63,8)** và cùng ruột (khay pin 2×18650 + mạch ở tầng dưới). Nếu cổng kiểm lắp/in của C
  không đạt thì "hạ tháp" thành A mà không đổi khay pin, jack, đế → rủi ro thấp.
- B chỉ chọn nếu Tuan muốn **cùng chân 10×10 với bộ não cấp 0** (tái dùng khay pin v0.2); đổi lại 4 cổng 2 hàng cần jack xếp chồng.

## 2. Ngôn ngữ chung (cùng họ với cấp 0)
Hộp bo mềm, **thân màu chức năng + nắp trắng 3,2 mm có núm**, đường chia thân/nắp là rãnh chữ V (bo 1,2 mm cả hai bên). Cấp A "kỹ thuật hơn" nhờ:
nút nguồn kim loại có vòng LED, ma trận đèn, hàng lỗ chốt hông, cổng có vòng màu + nhãn hình trên nền trắng.
Từ khóa: **vui – rõ – chắc tay**. Không dùng dáng/màu/logo LEGO SPIKE/WeDo (không có hình sáu cạnh hub, không cam-vàng-LEGO; ma trận đặt lệch theo từng phương án).
- Lưới: kích thước ngoài = n×8 − 0,2; tầng 9,6; nắp 3,2; núm Ø5,10 cao 1,8; lỗ chốt hông Ø4,92, bước 8, hàng ở z = 8 hoặc 16 mm (bội 8 từ đáy).
- Bo cạnh thân/nắp 1,2 mm (chỗ cầm ≥ 1 mm). Đáy tiếp bàn: **vát 0,8 mm** thay vì bo (in không support).
- Thành vỏ ≥ 1,6 mm; chữ/nhãn nổi 0,6 mm, nét ≥ 0,8 mm; khe lắp theo fit-library (**TODO**: số ép núm/lỗ chốt PETG chờ mẫu in thử – ảnh chỉ vẽ).
- Tách part kiểu cấp 0 (thân + nắp + khay trong), mọi mặt ráp có gờ âm dương/chốt (xem `maker/CLAUDE.md`); chi tiết gờ để kỹ sư.

## 3. CMF
| Chi tiết | Màu (PETG Basic, theo brick-system.json) | Ghi chú |
|---|---|---|
| Hub thân | vàng "bộ não" #F5C400 | |
| Nắp (cả mặt dốc của C) | trắng #EDEDE7 | |
| Khối motor | xanh dương "chuyển động" #2E6FD8 | |
| Cảm biến màu, cảm biến khoảng cách | cam "sự kiện" #F28C28 | |
| Nút Chạy / Chọn | xanh lá #2E9E57 / trắng-xám | in rời, 1 màu |
| Vòng cổng + hình ▲ ★ ● ■ | đỏ #E5484D / tím #8E44AD / xanh lá #2E9E57 / xanh #2E88E8 | **TODO** khớp màu cổng cấp 0 khi có bảng chính thức |
| Nút nguồn | kim loại (lắp mua) + vòng LED xanh lá | **TODO** chọn nút (Ø12–16) |
| Chữ STLAB + cú | 5 màu theo logo `studio/design/brand/` | nhỏ, nổi 0,6; có thể thay bằng 1 màu để bớt AMS |
Tối đa 3 màu in + điểm nhấn; nhãn nhiều màu là phần dán/in rời (hạn chế AMS: tách part đơn sắc).
Bề mặt: mặt đáy Textured PEI, mặt nhìn thấy in mịn (mặt trên nắp in úp xuống bàn để mịn nếu cần – kỹ sư quyết).

## 4. Ba phương án hub
Bên trong dự kiến (số giữ chỗ từ brief; **TODO** gate lắp): DevKit ESP32-S3 69 × 25,4; 2 × 18650 (Ø18,4 × 65,2) cạnh nhau; BMS 45 × 10 × 2; mạch sạc ~22 × 17; jack RJ45 thân 15,3 × 13,4 (mạch 34 × 28); loa, nút nguồn Ø12–16, USB-C, LED sạc.

| | A Phiên ngang | B Khối vuông | C Bậc thang (khuyến nghị) |
|---|---|---|---|
| Đế | 12×8 = 95,8 × 63,8 | 10×10 = 79,8 × 79,8 | 12×8 = 95,8 × 63,8 |
| Cao | 47,8 (5 tầng) | 47,8 (5 tầng) | 28,6 trước / 47,8 sau (3 / 5 tầng) |
| Cổng | 2 mỗi đầu hông (pitch 26) | 4 cổng lưới 2×2 mặt trước (pitch 40 × 19) | 4 cổng 1 hàng mặt sau (pitch 24) |
| Ma trận 5×5 | trái-giữa nắp, 29,8 × 29,8, bước 5 | giữa-sau nắp | trên mặt dốc 45°, bên trái |
| Nút nguồn Ø17,6 (vòng LED) | góc trên-phải nắp | góc trước-trái | mặt dốc, giữa |
| Nút Chạy Ø14 / Chọn Ø11–14 | cạnh nút nguồn | 1 hàng ở mép trước nắp | trên mặt dốc, bên phải |
| Loa / USB-C + LED sạc | mặt trước phải / mặt sau | mặt sau | hông phải thấp tháp / hông trái tháp |
| Lỗ chốt hông | 2 mặt dài (12 lỗ) + 2 đầu (8 lỗ) | 3 mặt (10 lỗ) | mặt trước, 2 hông, mặt sau |
| Ưu | dễ in/ráp nhất; cùng khuôn cấp 0; nhiều lỗ chốt | cùng chân 10×10 với não cấp 0; cổng gọn 1 mặt | đẹp, dễ đọc, 4 cổng thẳng hàng, sàn núm phía trước |
| Nhược | hơi "hộp"; chừa ~36 mm hai đầu cho phích | hàng cổng chen kín mặt trước, ít lỗ chốt; pin 65 trong lòng 76,6 | 2 mức, nắp dốc phức tạp; tháp sau rộng 31,9 mm chỉ vừa DevKit 25,4 |

In (chưa slice): A, B – thân úp đáy xuống bàn, nắp in phẳng, không support. C – mặt dốc 45° đúng **giới hạn** (≥ 45°); nắp dốc nên in rời nằm phẳng, kiểm bằng printability trước khi chốt.
Cổng ngang cắm vào hông: vùng lỗ jack để trống, báo support nếu cần (Tuan tô).

## 5. Ba khối phụ (đều 1 jack RJ45, lưới 8 mm)
- **Motor encoder** (xanh dương) 8×4 núm: 63,8 × 31,8 × 28,6. Trục ra **lỗ chữ thập** Technic STLab trên hông +y, vành trắng Ø16,8 + **12 vạch chia góc** (gợi "đo góc"); jack ở đầu khối; lỗ chốt 3 mặt còn lại. Khoang motor+encoder ~40 × 24 × 24 trong khi lòng chỉ còn ≈ 23,8 cao → **TODO** chọn motor, có thể phải tăng lên 4 tầng.
- **Cảm biến màu** (cam) 6×4: 47,8 × 31,8 × 28,6. Cửa sổ ở **đáy** có 4 LED trắng + ô cảm biến (nhìn xuống sàn); nắp có 3 chấm RGB; logo ở hông trước. **TODO** chọn module, khoảng cách đáy-sàn (ảnh thử 6 mm trên chân, số thật chờ datasheet).
- **Cảm biến khoảng cách** (cam) 8×4: 63,8 × 31,8 × 28,6. Đôi "mắt" Ø16 (vành trắng Ø21 nhô 4 mm) trên mặt trước, pitch 26; dấu sóng âm trên nắp. **TODO** chọn module siêu âm 2 mắt hay ToF (nếu ToF thì thay 2 mắt bằng 1 mắt + 1 LED).

## 6. Đã sửa gì sau khi nhìn ảnh
- Vòng 1 quá sáng, nắp trắng cháy → giảm ánh sáng, nền xám xanh.
- Hai hàng lỗ chốt quá dày, lấn cổng → còn 1 hàng (z=16) ở mặt dài, z=8 ở mặt có cổng; nâng cổng lên z=24 để hết chạm hàng lỗ.
- USB-C hub C nổi lơ lửng ngoài thành thấp → dời ra sau vào vùng tháp.
- Xe cấp A: phích đâm vào motor (khe 12 mm) → chừa 36 mm; góc nhìn đổi ra phía sau để thấy dây.
- Trục motor: dấu chữ thập bị nắp vành che → nâng chữ thập.
- Biểu tượng sóng âm bị núm che → bỏ 4 núm quanh biểu tượng; thêm logo lên các khối.

## 7. Cần quyết (Tuan)
1. Chọn C (khuyến nghị), A hoặc B.
2. Hub có cần **2 nút bấm** (Chạy + Chọn) như ảnh, hay 1 nút Chạy + nút nguồn?
3. Motor nào (N20 encoder hay motor TT + đĩa encoder) – quyết kích thước khối motor (3 hay 4 tầng).
4. Màu 4 cổng ▲ ★ ● ■: giữ như ảnh hay đồng bộ cấp 0.

## 8. TODO / không bịa
Số ép núm Ø5,10 và lỗ Ø4,92 PETG (in thử); chọn nút nguồn, loa, motor, module màu, module khoảng cách; jack RJ45 xếp chồng (phương án B) và pitch 24 mm (C) có đủ chỗ cho mạch jack 34 × 28 không; gate lắp ráp mọi cặp part;
hình dạng chi tiết gờ âm dương; kiểm in nắp dốc C; vị trí lỗ thoát nhiệt (khay pin kín, BMS/driver); luồng dây không ép vào mép nhựa.
