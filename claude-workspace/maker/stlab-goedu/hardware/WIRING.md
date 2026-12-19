# Hướng dẫn đi dây – Hub STLab GoEdu + các khối

Dành cho Tuan / giáo viên lắp ráp (người lớn). Học sinh **không** hàn và không mở hub; học sinh chỉ cắm cáp RJ45 theo bài học.
Sơ đồ chi tiết từng bộ phận (mỗi tab 1 bộ phận): `hub-wiring.yaml` (Toolhub → Dự án → STLab GoEdu → Hướng dẫn).
Bản cũ 2 cổng `brain-wiring.yaml` **không dùng để lắp** (chỉ còn cho test firmware cũ).

## ⚠ An toàn – đọc trước
- **Pin Li-ion 2S (7,4 V, đầy 8,4 V)**: không làm chập 2 cực, không hàn lâu vào thân cell (nối bằng lá niken, hàn điểm hoặc chấm thiếc thật nhanh), cell móp/phồng/nóng → bỏ.
  Cell đang có là cell quấn lại vỏ: kiểm 6 bước ở `power-board-spec.md` trước khi lắp.
- Lắp theo thứ tự: **mọi dây tín hiệu và 5 V trước, nối pin sau cùng.** Trước khi nối pin: đo điện trở P+ ↔ P− (không được ≈ 0 Ω).
- Lần cấp điện đầu: **rút đầu Dupont 5V của DevKit** (dây 5V vào DevKit dùng Dupont cái, các dây khác hàn) → đo đầu ra mạch 5 V = 4,9–5,1 V, rồi mới cắm lại.
  Mạch 5 V là **LM2596S** có **chỗ biến trở để trống** – áp ra do nhà sản xuất cố định, không chỉnh được bằng tua vít. Thử riêng theo mục 2 **trước khi** lắp vào hub.
- **Cầu chì sát P+**; nút nguồn tự khóa Ø12 phải chịu được dòng motor (`TODO` dòng định mức – nếu nhỏ hơn tổng dòng, dùng nút điều khiển MOSFET, hỏi Claude).
- Mạch sạc CN3302 và BMS **không cân bằng cell**: sạc có người trông, không qua đêm; 2 cell lệch áp > 0,1 V thì sạc lẻ từng cell trước.
- Cổng RJ45 chỉ cắm khối STLab – **không cắm vào ổ mạng / PoE** (có thể cháy khối). Cáp STLab dán nhãn màu riêng.
- Mỏ hàn ~350 °C: làm trên đế chịu nhiệt, xa trẻ em; hàn xong để nguội trước khi đóng vỏ.

## Dụng cụ
Mỏ hàn + thiếc, kìm tuốt dây, dây silicone 24–26 AWG (đỏ 5 V/pin, đen GND, màu khác cho tín hiệu), ống co nhiệt, đồng hồ vạn năng,
kìm bấm RJ45 + đầu RJ45 + cáp Cat5e, băng keo xốp 1 mm, xốp 4 mm (đệm cell), tua vít lục giác 1,5 (vít M2.5×6 BHCS: 3 vít nắp + 4 vít khay),
tua vít bake nhỏ + **vít nhọn tự tạo ren** (`TODO` ghi cỡ × dài đang dùng) cho mọi trụ lỗ Ø1,5: 4 vít/mạch RJ45, 2 vít LM2596S, 4 vít/L9110S, 2 vít mạch sạc.

## 0. Cáp RJ45 (mỗi khối 1 sợi, 20–30 cm)
1. Bấm **thẳng T568B cả 2 đầu** (cáp mạng thường).
2. Đo thông mạch đủ **8 chân** (1-1 … 8-8), không chân nào chạm nhau.
3. Dán nhãn "chỉ cắm khối STLab".

## 1. Các khối ngoại vi (mỗi khối: 1 mạch RJ45 ra chân + 1 điện trở ID + linh kiện)
Chân mạch RJ45: **1-2 = 5 V · 3 = ID · 4-5 = GND · 6 = SIG_A · 7 = MOT_A · 8 = MOT_B**. Điện trở ID nối **chân 3 ↔ GND** ngay trên mạch.
Hàn dây vào mạch **trước** khi đặt mạch vào khối; không hàn header đực chĩa xuống (vướng gờ kê). Xong: bắt 4 vít nhọn tự tạo ren (trụ lỗ Ø1,5) giữ mạch.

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
5. Sờ chip sau 1 phút không tải: không được nóng. Khi lắp: bắt 2 **vít nhọn tự tạo ren** qua 2 lỗ Ø3,0 chéo góc vào 2 trụ lỗ Ø1,5 ở góc trước phải tầng mạch.
6. Pin 2S xuống thấp (~6,4 V) thì 5 V có thể tụt: LM2596 cần vào cao hơn ra (`TODO` sụt áp theo datasheet). Firmware báo pin yếu ở 6600 mV.

## 3. Hub (thứ tự lắp)
Thứ tự chi tiết từng bước + bảng dây có ô ☐ đánh dấu: **mục 5 của bản PDF** (`make_wiring_pdf.py`, sinh từ mục `assembly` trong `hub-wiring.yaml`).
Tóm tắt (hub v0.2, rà lại 2026-12-19): **H1** LM2596S (đã thử) → **H2** DevKit (úp, chân hướng lên) → **H3** cổng C/D vách sau → **H4** nút nguồn + cầu chì + chia áp →
**H5** 2 L9110S (khay) → **H6** cổng A/B hông + loa (khay) – dây khay lên tầng mạch qua **2 khe dây ở 2 hông** → **H7** nắp, đóng nắp bằng 3 vít **từ mặt dưới sàn tầng mạch** →
**H8 pin + BMS + sạc – LUÔN CUỐI**, úp tầng mạch lên khay, 4 vít từ đáy khay → đo theo mục An toàn → cắm Dupont 5V DevKit.
**Vì sao thứ tự này:** nắp bắt vít từ dưới sàn tầng mạch, nên phải đóng nắp trước khi ghép khay; sau khi đóng nắp không với tới DevKit nữa → mọi dây vào DevKit (kể cả từ khay) phải hàn xong trước bước H7.
Mở hub để sửa: tháo 4 vít đáy khay → nhấc tầng mạch → tháo 3 vít nắp từ dưới sàn.

Chip: **ESP32-DevKitC V4 38 chân (WROOM-32D)**, Tuan chốt 2026-12-16 (đổi từ ESP32-S3). Chân 34–39 chỉ vào (ID có R kéo lên ngoài).

| Chức năng | GPIO | | Chức năng | GPIO |
|---|---|---|---|---|
| Cổng A ▲ – ID / SIG_A / motor IA, IB | 36 / 25 / 4, 16 | | Ma trận DIN | 13 |
| Cổng B ★ – ID / SIG_A / motor IA, IB | 39 / 26 / 17, 18 | | Nút Chạy / nút Chọn (= BOOT) | 15 / 0 |
| Cổng C ● – ID / SIG_A / motor IA, IB | 34 / 27 / 19, 21 | | Loa (PWM) | 14 |
| Cổng D ■ – ID / SIG_A / motor IA, IB | 35 / 33 / 22, 23 | | Gyro | **bỏ** (hub v0.2 hết chân I2C) |
| Đo pin (chia áp) | 32 | | Đèn nút Chạy + Chọn (qua NPN) | 2 |
| **Không dùng** | 1, 3 (UART log), 6–11 (flash), 12 (strapping, không kéo lên) | | **Còn trống** | 5, 12 |

Linh kiện chưa chọn (`TODO`, chỉ chừa chân): module ma trận 5×5, loa + mạch khuếch đại, PTC, cầu chì. Mạch 5 V đã chốt: LM2596S (Tuan 2026-12-15).

## 4. Thử sau khi lắp
1. Bật nút nguồn: đèn nút nguồn sáng; đèn nút Chạy/Chọn tắt, ma trận chưa sáng (chưa có firmware) là bình thường.
   Có firmware: **đèn nút Chạy + Chọn = đèn trạng thái** (không còn đèn riêng) – sáng liền: sẵn sàng · nháy chậm: đang nối Wi-Fi · nháy đôi: chế độ điểm phát · nháy nhanh: pin yếu, sạc ngay.
2. Nạp firmware hub (Claude chuẩn bị) → app Cấp 2 → màn **Thiết bị**: cắm lần lượt từng khối, cổng phải hiện đúng loại khối.
3. Thử từng khối bằng nút thử trên màn Thiết bị trước khi cho học sinh dùng.

<!-- wiring -->
