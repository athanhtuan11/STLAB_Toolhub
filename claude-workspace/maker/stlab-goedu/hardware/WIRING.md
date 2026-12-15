# Hướng dẫn đi dây – Hub STLab GoEdu + các khối

Dành cho Tuan / giáo viên lắp ráp (người lớn). Học sinh **không** hàn và không mở hub; học sinh chỉ cắm cáp RJ45 theo bài học.
Sơ đồ chi tiết từng bộ phận (mỗi tab 1 bộ phận): `hub-wiring.yaml` (Toolhub → Dự án → STLab GoEdu → Hướng dẫn).
Bản cũ 2 cổng `brain-wiring.yaml` **không dùng để lắp** (chỉ còn cho test firmware cũ).

## ⚠ An toàn – đọc trước
- **Pin Li-ion 2S (7,4 V, đầy 8,4 V)**: không làm chập 2 cực, không hàn lâu vào thân cell (nối bằng lá niken, hàn điểm hoặc chấm thiếc thật nhanh), cell móp/phồng/nóng → bỏ.
  Cell đang có là cell quấn lại vỏ: kiểm 6 bước ở `power-board-spec.md` trước khi lắp.
- Lắp theo thứ tự: **mọi dây tín hiệu và 5 V trước, nối pin sau cùng.** Trước khi nối pin: đo điện trở P+ ↔ P− (không được ≈ 0 Ω).
- Lần cấp điện đầu: **chưa cắm DevKit** → đo đầu ra mạch 5 V = 4,9–5,1 V, rồi mới cắm DevKit.
  Mạch 5 V là **LM2596S** có **chỗ biến trở để trống** – áp ra do nhà sản xuất cố định, không chỉnh được bằng tua vít. Thử riêng theo mục 2 **trước khi** lắp vào hub.
- **Cầu chì sát P+**; nút nguồn tự khóa Ø12 phải chịu được dòng motor (`TODO` dòng định mức – nếu nhỏ hơn tổng dòng, dùng nút điều khiển MOSFET, hỏi Claude).
- Mạch sạc CN3302 và BMS **không cân bằng cell**: sạc có người trông, không qua đêm; 2 cell lệch áp > 0,1 V thì sạc lẻ từng cell trước.
- Cổng RJ45 chỉ cắm khối STLab – **không cắm vào ổ mạng / PoE** (có thể cháy khối). Cáp STLab dán nhãn màu riêng.
- Mỏ hàn ~350 °C: làm trên đế chịu nhiệt, xa trẻ em; hàn xong để nguội trước khi đóng vỏ.

## Dụng cụ
Mỏ hàn + thiếc, kìm tuốt dây, dây silicone 24–26 AWG (đỏ 5 V/pin, đen GND, màu khác cho tín hiệu), ống co nhiệt, đồng hồ vạn năng,
kìm bấm RJ45 + đầu RJ45 + cáp Cat5e, băng keo xốp 1 mm, tua vít lục giác 1,5 (vít M2.5×6).

## 0. Cáp RJ45 (mỗi khối 1 sợi, 20–30 cm)
1. Bấm **thẳng T568B cả 2 đầu** (cáp mạng thường).
2. Đo thông mạch đủ **8 chân** (1-1 … 8-8), không chân nào chạm nhau.
3. Dán nhãn "chỉ cắm khối STLab".

## 1. Các khối ngoại vi (mỗi khối: 1 mạch RJ45 ra chân + 1 điện trở ID + linh kiện)
Chân mạch RJ45: **1-2 = 5 V · 3 = ID · 4-5 = GND · 6 = SIG_A · 7 = MOT_A · 8 = MOT_B**. Điện trở ID nối **chân 3 ↔ GND** ngay trên mạch.
Hàn dây vào mạch **trước** khi đặt mạch vào khối; không hàn header đực chĩa xuống (vướng gờ kê). Xong: bắt 4 vít M2.5×6 giữ mạch.

| Khối | R ID | Nối | Để hở |
|---|---|---|---|
| Đèn (KB003) | 4,7 kΩ | 5 V → 5V LED · GND → GND · SIG_A (6) → DIN | 7, 8 |
| Servo (PG001/PG002) | 1 kΩ | 5 V → V+ · GND → GND · SIG_A (6) → SIG | 7, 8 |
| Motor (030 / TT) | 10 kΩ | MOT_A (7) → motor + · MOT_B (8) → motor − | 1-2 (5 V), 6 |
| Chạm (XA008) | 2,2 kΩ | SIG_A (6) → SIG · GND → GND · 5 V → VCC (`TODO` kiểm XA008 cần 5 V hay để hở) | 7, 8 |

Kiểm từng khối trước khi đóng nắp (đồng hồ ở thang Ω, đo giữa chân 3 và 4 của jack): đèn ≈ 4,7 k · servo ≈ 1 k · motor ≈ 10 k · chạm ≈ 2,2 k.
Motor quay ngược chiều mong muốn → đảo 2 dây motor (không đổi trong app).

## 2. Mạch 5 V LM2596S – thử riêng TRƯỚC khi lắp (bo 20 × 42 × 9)
Pad hàn dây ở 4 góc: **IN+ / IN−** một đầu bo, **OUT+ / OUT−** đầu kia. IN− và OUT− thông nhau (GND chung).
1. Hàn 4 dây silicone **22 AWG** (đỏ IN+, đen IN−, đỏ có băng dán "5V" OUT+, đen OUT−), dài đủ tới chỗ đặt trong hub, bọc co nhiệt.
2. Cấp vào IN+/IN− bằng pin 2S đã kiểm (7,4–8,4 V) **qua cầu chì**, chưa nối gì ở OUT.
3. Đo OUT+ ↔ OUT−: phải **4,9–5,1 V**. Ngoài khoảng này → **dừng, không nối DevKit**, báo Claude (phải hàn thêm biến trở hoặc đổi điện trở hồi tiếp).
4. Đảo cực thử? **Không** – LM2596S không chống ngược cực; nối nhầm IN+/IN− là cháy mạch.
5. Sờ chip sau 1 phút không tải: không được nóng. Khi lắp: bắt 2 vít **M2.5×6** qua 2 lỗ Ø3,0 chéo góc vào trụ trong hub (vị trí trụ: hub v0.2).
6. Pin 2S xuống thấp (~6,4 V) thì 5 V có thể tụt: LM2596 cần vào cao hơn ra (`TODO` sụt áp theo datasheet). Firmware báo pin yếu ở 6600 mV.

## 3. Hub (thứ tự lắp)
1. **Tầng mạch – ESP32-S3 DevKitC-1**: hàn dây vào chân header theo bảng GPIO dưới (dây hàn, không Dupont; chừa 8,5 mm + uốn 6 mm).
2. **2 module L9110S**: IN theo bảng; VCC/GND module lấy từ **sau nút nguồn** (7,4 V); OA/OB ra chân 7/8 của 4 mạch cổng.
3. **4 mạch RJ45 cổng**: 5 V qua **PTC riêng từng cổng**, GND, ID (+ điện trở kéo lên 10 kΩ lên 3V3), SIG_A (nối tiếp 330 Ω – `TODO`).
4. **Nắp**: ma trận 5×5 (DIN qua 74AHCT125 + 330 Ω), nút Chạy/Chọn (1 chân về GPIO, 1 chân về GND; LED nút 3–6 V về 5 V = OUT+ LM2596S).
   Nút Ø12: hàn dây **trước** khi luồn qua lỗ, rồi siết ốc lục giác 14 × 2,3 từ mặt trong (cờ lê 14 hoặc kìm, siết vừa tay – nhựa PETG nứt nếu siết quá).
5. **Khay**: 2 cell nối tiếp bằng lá niken → BMS (B−, BM, B+) → P+ qua cầu chì → nút nguồn (C → NO) → **IN+ LM2596S** + VCC 2 L9110S; mạch sạc CN3302 vào P+/P−.
   LED nút nguồn lấy từ **OUT+ LM2596S** (5 V), không lấy 7,4 V. Dây pin/motor (P+, NO, VCC L9110S) dùng 22 AWG.
   Chia áp đo pin lấy **sau nút nguồn** (tắt máy không hao pin).
6. Đo theo mục An toàn, rồi mới nối pin, rồi mới cắm DevKit.

| Chức năng | GPIO | | Chức năng | GPIO |
|---|---|---|---|---|
| Cổng A ▲ – ID / SIG_A / motor IA, IB | 1 / 4 / 39, 40 | | Ma trận DIN | 13 |
| Cổng B ★ – ID / SIG_A / motor IA, IB | 2 / 5 / 41, 42 | | Nút Chạy / nút Chọn | 14 / 12 |
| Cổng C ● – ID / SIG_A / motor IA, IB | 6 / 15 / 17, 18 | | Loa (PWM) | 11 |
| Cổng D ■ – ID / SIG_A / motor IA, IB | 7 / 16 / 21, 47 | | Gyro SDA / SCL | 8 / 9 |
| Đo pin (chia áp) | 10 | | **Không dùng** | 0, 3, 19, 20, 26–38, 43–46, 48 |

Linh kiện chưa chọn (`TODO`, chỉ chừa chân): module ma trận 5×5, loa + mạch khuếch đại, gyro, PTC, cầu chì. Mạch 5 V đã chốt: LM2596S (Tuan 2026-12-15).

## 4. Thử sau khi lắp
1. Bật nút nguồn: LED nút sáng, ma trận chưa sáng (chưa có firmware) là bình thường.
2. Nạp firmware hub (Claude chuẩn bị) → app Cấp 2 → màn **Thiết bị**: cắm lần lượt từng khối, cổng phải hiện đúng loại khối.
3. Thử từng khối bằng nút thử trên màn Thiết bị trước khi cho học sinh dùng.

<!-- wiring -->
