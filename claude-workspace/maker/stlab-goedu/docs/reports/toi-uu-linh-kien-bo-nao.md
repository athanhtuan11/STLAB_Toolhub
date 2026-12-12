# Gộp linh kiện bộ não / hub GoEdu – báo cáo tham khảo

*2026-12-12 · Claude · **chỉ báo cáo, không sửa code/CAD/params**; Tuan quyết rồi mới làm.*
*Quy ước: số có link = có nguồn (tra 2026-12-12); "(ước tính)" = Claude tính, chưa ai kiểm; không có nguồn = `TODO`.*
*Tên file: kebab-case theo `.claude/rules/stlab-shared-rules.md` (báo cáo cũ trong thư mục này đặt tên tiếng Việt có dấu – không theo quy ước).*

## Tóm tắt
- Ruột hiện tại chiếm chỗ chủ yếu ở **mạch RJ45 ra chân 33×27 (2–4 cái)**, DevKit 62,7×25,4, LM2596 ~43×21 và 2×L9110S. Cộng diện tích bo cấp 2 ≈ **7 900 mm²** (ước tính, chưa tính chiều cao jack/tụ).
- **Không có board bán sẵn nào gộp đủ** "ESP32-S3 + sạc 2S có cân bằng + BMS + 4 motor + 4 cổng RJ45". Gần nhất: **DFRobot Romeo ESP32-S3** (S3 N16R8 + 4 kênh motor 2,5 A + VIN 7–24 V + 5 V 2 A) – vẫn thiếu sạc/BMS/RJ45.
- Pin hiện tại có **2 lỗ hổng an toàn**: BMS JH-886108 và mạch sạc CN3302 **đều không cân bằng cell**. Gộp nguồn nên sửa luôn chỗ này (IC sạc có cân bằng như IP2326, hoặc BMS có cân bằng).
- Driver: **DRV8833 / TB6612FNG** nhỏ hơn và chịu dòng hơn L9110S; DRV8833/DRV8848 có **hạn dòng** (giảm nguy cơ kẹt tay khi motor bị chặn). Không IC nào đọc encoder – ESP32-S3 tự đếm bằng PCNT (ESP32-C3 **không có** PCNT).
- 1S + boost 5 V gọn và an toàn hơn về pin, nhưng motor/servo dùng chung boost dễ sụt áp reset; giữ **2S** cho hub cấp 2 hợp lý hơn.
- **Khuyến nghị chính:** "bo nền STLab" (PCB 2 lớp tự thiết kế, **hàn tay tại lab**) mang DevKit/module + jack RJ45 hàn thẳng + 2×DRV8833 + buck nhỏ + điện trở ID/chia áp/nâng mức → bỏ gần hết dây hàn, bỏ mạch RJ45 ra chân. **Dự phòng:** Romeo ESP32-S3 cho hub cấp 2. PCBA gộp hết (JLCPCB) để **sau** khi bo nền chạy ổn.

## Khuyến nghị

### Chính – Bo nền tự thiết kế, hàn tay (v0.3 bộ não / v0.2 hub)
Một PCB 2 lớp làm "xương sống", linh kiện xuyên lỗ hoặc module cắm:
- DevKitC-1 cắm header (giữ nguyên chân GPIO trong `pins.h`, firmware không đổi) – hoặc hàn module ESP32-S3-WROOM-1 25,5 × 18 mm ([JLCPCB C2913202](https://jlcpcb.com/partdetail/EspressifSystems-ESP32_S3_WROOM_1N16R8/C2913202)) nếu Tuan hàn được SMD lớn.
- **Jack RJ45 90° hàn thẳng lên bo** (bỏ mạch ra chân 33×27) – kích thước jack: `TODO` đo jack Tuan đã mua.
  ⚠️ Ngược với quyết định 2026-12-04 (CLAUDE.md dự án: "bỏ hàn chân jack trần", dùng mạch ra chân bán sẵn). Lý do lúc đó là hàn jack trần lên dây; khi có PCB thì jack hàn vào lỗ trên bo như module – cần Tuan quyết lại (câu hỏi 6).
- 2 × DRV8833 (module hoặc IC HTSSOP) thay 2 × L9110S; 5 V: **Pololu D24V22F5** 17,8×17,8×8, 2,5 A, có chống ngược cực ([Pololu 2858](https://www.pololu.com/product/2858)) thay LM2596 ~43×21×14.
- Trên bo luôn: điện trở kéo lên ID, chia áp pin, 74AHCT125 nâng mức, công tắc nguồn từng cổng + PTC (chọn IC `TODO`).
- Pin vẫn ở khay dưới trong bộ não (đã chốt), nhưng đổi mạch sạc sang loại **có cân bằng** (xem mục 2).

Đánh đổi: (+) rủi ro thấp – mạch nguồn Li-ion vẫn là module đã thành phẩm; thay từng module khi hỏng; firmware giữ nguyên; tự hàn được; lô nhỏ rẻ. (−) Vẫn to hơn PCBA; vẫn phải hàn ~100–200 mối/bo (ước tính); cần học vẽ PCB (KiCad) hoặc giao agent vẽ + Tuan duyệt.

### Dự phòng – DFRobot Romeo ESP32-S3 (DFR0994) cho hub cấp 2
Cùng module N16R8 với DevKit, **4 kênh H-bridge 2,5 A**, VIN 7–24 V (cắm thẳng 2S), VM 5–24 V, 5 V ra tối đa 2 A, có cổng camera DVP + microSD ([wiki DFR0994](https://wiki.dfrobot.com/SKU_DFR0994_Romeo_ESP32_S3_Development_Board)); **$46,90** (≥10 cái $44) ([DFRobot](https://www.dfrobot.com/product-2743.html)).
Đánh đổi: (+) bỏ DevKit + 2 × L9110S + LM2596 ngay, không vẽ mạch. (−) Đắt (~gấp nhiều lần tự ráp – giá module rời `TODO`); **kích thước mâu thuẫn trên trang hãng** ("25,4×60 mm" nhưng "2,95×3,54 in" ≈ 75×90 mm) → `TODO` hỏi hãng/đo; không có sạc/BMS, không IMU/loa, không RJ45; chân GPIO khác DevKit → sửa `pins.h`; chip driver không ghi tên; một nguồn cung.

## Bảng so sánh

### 1. Board ESP32 tích hợp sẵn
| Board | Kích thước (mm) | Gộp được | Còn thiếu | Giá | Nguồn |
|---|---|---|---|---|---|
| **DFRobot Romeo ESP32-S3** DFR0994 | 25,4×60 (mâu thuẫn, `TODO`) | S3 N16R8, 4 motor 2,5 A, VIN 7–24 V, 5 V 2 A | sạc, BMS, RJ45, IMU, loa | $46,90 | [wiki](https://wiki.dfrobot.com/SKU_DFR0994_Romeo_ESP32_S3_Development_Board), [shop](https://www.dfrobot.com/product-2743.html) |
| DFRobot Romeo mini ESP32-C3 DFR1063 | 47×38,5 | C3, 2 motor 1,7 A, VIN 5–12 V, cổng servo | sạc, BMS; C3 không PCNT | `TODO` | [wiki](https://wiki.dfrobot.com/SKU_DFR1063_Romeo_mini_Control_Board_ESP32_C3) |
| Waveshare General Driver for Robots | 65×65 | ESP32-WROOM-32 (**không phải S3**), TB6612FNG 2 motor encoder / 4 motor, vào 7–13 V (2S/3S), IMU 9 trục, INA219 đo dòng | sạc, BMS, RJ45 | `TODO` | [wiki](https://waveshare.com/wiki/General_Driver_for_Robots) |
| M5Stack CoreS3 | 54×54×15,5 | S3 16 MB/8 MB, IMU BMI270, loa 1 W (AW88298), pin 500 mAh, PMU AXP2101, màn hình | motor (cần module thêm), RJ45 | `TODO` | [docs](https://docs.m5stack.com/en/core/CoreS3) |
| M5Stack Module 4EncoderMotor (cho Core) | 54×54×13,1 | 4 motor **có đọc encoder AB**, đo dòng INA199, vào 6–12 V, tối đa 3 A | MCU riêng STM32 – giao I2C | `TODO` | [docs](https://docs.m5stack.com/en/module/Module_4EncoderMotor) |
| M5Stack Atomic Motion Base v1.2 (cho Atom) | 75,4×24×20,7, 41 g | 1S 18350 900 mAh + sạc 5 V 1,18 A + DW01 bảo vệ, 2 motor 1 A, 4 servo 0,4 A | chỉ 2 motor, pin nhỏ | `TODO` | [docs](https://docs.m5stack.com/en/atom/Atomic_Motion_Base_v1.2) |
| LilyGO T-Energy-S3 | 91,5×32×20 (bên thứ ba) | S3 16/8 MB + **đế 18650 1S** + sạc HX6610S | motor, RJ45 | $9,70 | [lilygo.cc](https://lilygo.cc/products/t-energy-s3), [cnx](https://www.cnx-software.com/2024/06/25/lilygo-t-energy-s3-esp32-s3-board-offers-18650-battery-holder-two-20-pin-gpio-headers/) |
| Adafruit ESP32-S3 Feather | 52,3×22,7×7,2 | S3 (4 MB/2 MB), sạc LiPo 1S, đo pin MAX17048 | motor; flash nhỏ hơn N16R8 | $17,50 | [Adafruit 5477](https://www.adafruit.com/product/5477) |
| Seeed XIAO ESP32S3 | 21×17,8 | S3 8 MB PSRAM, sạc 1S (50–100 mA) | ít GPIO (11), sạc rất chậm | `TODO` | [wiki](https://wiki.seeedstudio.com/xiao_esp32s3_getting_started/) |
| Makeblock mBot2 (CyberPi + shield) | `TODO` | ESP32 (CyberPi), shield GD32 + **pin 3,7 V 2500 mAh** + sạc 5 V 2 A, 2 motor encoder + 2 motor DC | hệ đóng, không mua riêng dễ | `TODO` | [Makeblock support](https://support.makeblock.com/hc/en-us/articles/12739821665687) |
| CyberBrick XA003 + XA004 (đã có) | 22×27 · 29×30 | C3, 2 motor 1 A/cổng, servo 5 V ≤ 2 A/bên (tổng ≤ 3 A), vào 2S | xem mục 6 | đã có | `docs/component-dimension-sources.md` (PDF hãng đã ghim) |
| Unexpected Maker FeatherS3/ProS3 | `TODO` | S3 16/8 MB, sạc LiPo, đo pin | motor | `TODO` | [cnx](https://www.cnx-software.com/2022/10/06/unexpected-maker-tinys3-feathers3-and-pros3-boards-esp32-s3/) (bên thứ ba) |
| Espressif, SparkFun, Elecfreaks, Keyestudio | – | `TODO` chưa tra kịp; Elecfreaks chủ yếu cho micro:bit | | | |

Nhận xét: board "S3 + sạc" bán sẵn đều **1S và sạc dòng nhỏ** (dành cho cảm biến), không gánh nổi 4 motor. Board có driver (Romeo, Waveshare) thì **không có sạc**. → Không board nào thay được cả khay pin.

Chọn chip: **giữ S3** (có PCNT đếm encoder – [ESP-IDF S3 PCNT](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/pcnt.html); nhiều GPIO, firmware đã viết). **C3** không có PCNT/MCPWM trong ESP-IDF ([danh sách ngoại vi C3](https://docs.espressif.com/projects/esp-idf/en/stable/esp32c3/api-reference/peripherals/index.html)) → encoder phải đếm bằng ngắt GPIO. **C6** (Wi-Fi 6) / **P4** (không có Wi-Fi tích hợp – `TODO` dẫn datasheet): không thấy lợi cho dự án này.

### 2. Module nguồn
| Module | Kích thước (mm) | Thông số | Cân bằng / chống ngược | Giá | Nguồn |
|---|---|---|---|---|---|
| CN3302 (đang có) | 35,6×17×4,1 | boost USB-C → 8,4 V | **không cân bằng** | – | `power-board-spec.md` |
| **IC IP2326** (sạc boost 2S/3S USB) | VQFN-24 4×4 (IC) | 15 W, dòng đặt bằng điện trở ISET (vd 100 k ≈ 0,9 A, 180 k ≈ 0,5 A), NTC | IC có "集成充电均衡电路" (tích hợp cân bằng sạc) – **dòng cân bằng `TODO`**; nguồn khác: chỉ cân bằng 2S | `TODO` | [LCSC C2832094](https://www.lcsc.com/product-detail/C2832094.html), [ElectroDragon](https://w2.electrodragon.com/Chip-cn-dat/injoinic-dat/IP2326-dat/IP2326-dat.md) |
| Module IP2326 LaskaKit | 50×30, 10 g | 0,5–1,5 A chọn jumper | **trang ghi "không cân bằng"**, không chống quá dòng | €7,27 | [LaskaKit](https://laskakit.cz/en/la123029) |
| IC IP2368 | QFN-48 7×7 | 2–6 cell, sạc/xả 2 chiều tới 100 W, PD | cân bằng `TODO` | `TODO` | [LCSC C5203723](https://www.lcsc.com/product-detail/C5203723.html) |
| IP5306 (1S power bank SoC) | ESOP-8 | sạc 2,1 A, boost 5 V 2,4 A | 1S – không cần cân bằng | `TODO` | [LCSC C181692](https://www.lcsc.com/product-detail/C181692.html) |
| **Pololu D24V22F5** | 17,8×17,8×8 | 5,3–36 V → 5 V 2,5 A | **có** chống ngược | $26,95 | [Pololu 2858](https://www.pololu.com/product/2858) |
| Pololu D36V28F5 | 17,8×20,3×8,8 | 5,3–50 V → 5 V 3,2 A | có (tới 40 V) | $31,95 | [Pololu 3782](https://www.pololu.com/product/3782) |
| Pololu S9V11F5 | 7,6×11,4×3,8 | 2–16 V → 5 V 1,5 A (tăng/giảm áp) | **không** chống ngược | $6,95 | [Pololu 2836](https://www.pololu.com/product/2836) |
| LM2596 (đang mua) | ~43×21×14 | 3 A | không | – | (số của Tuan) |
| MP1584 / mini-360 / TPS5430 | `TODO` | `TODO` (trang MPS không tải được) | | | |

⚠️ Mâu thuẫn quan trọng: IC IP2326 có tính năng cân bằng nhưng **module bán sẵn có thể không nối phần cân bằng** (LaskaKit ghi rõ không có). Mua module nào phải hỏi/soi có dây giữa (BM) ra không.
Ghi chú: với 5 V cho 4 cổng + ESP32, S9V11F5 1,5 A có thể thiếu (4 servo); D24V22F5 2,5 A hợp hơn – `TODO` đo dòng servo thật.

### 3. Driver motor
| Driver | Áp motor | Dòng/kênh | Kênh | Hạn dòng / đo dòng | Nguồn |
|---|---|---|---|---|---|
| L9110S (đang dùng) | 2,5–12 V | 0,8 A | 2 | không | (shop, repo) |
| **DRV8833** | 2,7–10,8 V (tối đa 11,8 V) | 1,5 A RMS, 2 A đỉnh (gói PWP) | 2 | **có** hạn dòng PWM, bảo vệ quá dòng/nhiệt, chân lỗi | [TI](https://www.ti.com/product/DRV8833) |
| DRV8848 | 4–18 V | 2 A đỉnh, hạn dòng 1 A | 2 | có | [TI](https://www.ti.com/product/DRV8848) |
| TB6612FNG | tối đa 15 V (khuyến nghị 4,5–13,5 V – Pololu) | 1,2 A TB, 3,2 A đỉnh | 2 | không | [Toshiba](https://toshiba.semicon-storage.com/us/semiconductor/product/motor-driver-ics/brushed-dc-motor-driver-ics/detail.TB6612FNG.html), [Pololu 713](https://www.pololu.com/product/713) ($4,95) |
| AT8236 | `TODO` | `TODO` | 1 | `TODO` | chưa tra datasheet hãng |

- **Khuyến nghị DRV8833** (2 con cho 4 kênh): dòng gấp ~2 lần L9110S, có hạn dòng → motor kẹt không cháy, không bóp mạnh tay bé. Lưu ý 2S đầy 8,4 V còn cách trần 10,8 V khoảng 2,4 V – đủ nhưng không dư; nếu sau này lên 3S thì dùng DRV8848.
- Giá VN: module DRV8833 **14.000 ₫** tại icdayroi.com (tra 2026-12-12 qua kết quả tìm kiếm, chưa mở trang) – [icdayroi](https://icdayroi.com/mach-dieu-khien-dong-co-dc-drv8833).
- **Encoder:** không driver nào đọc; S3 đếm bằng PCNT. Nếu muốn tách hẳn: M5Stack 4EncoderMotor đếm sẵn 4 encoder + đo dòng qua I2C (nhưng là hệ M5Stack, 54×54).

### 4. Kiến trúc pin: 1S + boost vs 2S (hiện tại)
| | **2S 7,4 V (hiện tại)** | 1S 3,7 V + boost 5 V |
|---|---|---|
| Ví dụ | CyberBrick PC003 2S, Waveshare driver 2S/3S | mBot2 (3,7 V 2500 mAh), M5 Atomic Motion (18350) |
| Motor | Động cơ chạy thẳng từ pin, PWM giới hạn duty; dư áp cho tải nặng | Motor phải chạy 5 V qua boost (hoặc 3,7 V thẳng – yếu); 4 motor kẹt cùng lúc → boost sụt → **ESP32 reset** |
| Servo 5 V | qua buck – ổn | qua boost – dòng đỉnh servo kéo sụt áp |
| Sạc | cần sạc boost 2S + **cân bằng** (hiện thiếu) | sạc 1S đơn giản, không cần cân bằng, IC phổ biến (IP5306…) |
| An toàn | 2 cell nối tiếp, lệch cell nguy hiểm nếu không cân bằng | 1 cell (hoặc nhiều cell song song) – điện áp thấp, ít rủi ro lệch |
| Kích thước | 2 cell | 1 cell + boost (gọn hơn) |

Kết luận (suy luận): **hub cấp 2 giữ 2S** (4 motor TT + encoder). **Cấp 1** (2 cổng, tải nhẹ) có thể cân nhắc 1S + boost để đơn giản sạc – nhưng mất dùng chung khối motor/firmware ngưỡng pin với cấp 2. Đề nghị giữ 2S cả 2 cấp, sửa phần cân bằng.

### 5. PCBA gộp hết (JLCPCB) – ước lượng chi phí
Phí theo [JLCPCB PCBA price](https://jlcpcb.com/help/article/pcb-assembly-price) (tra 2026-12-12). ESP32-S3-WROOM-1-N16R8 là linh kiện **Extended, chỉ Standard PCBA, cần X-ray** ([JLCPCB C2913202](https://jlcpcb.com/partdetail/EspressifSystems-ESP32_S3_WROOM_1N16R8/C2913202)) → phải dùng Standard:
- Cố định mỗi đơn: setup $25,56 (1 mặt) + stencil $8,21 + nạp linh kiện extended $1,53/loại + hàn tay $3,58 (jack RJ45, header) + xác nhận vị trí $0,45 + phí xử lý Standard ≥ $14,93.
- Theo mối hàn: SMT $0,0016/mối; hàn tay $0,0164/mối.
- **Ước tính phí cố định** (giả sử 15 loại extended): ≈ $25,56 + 8,21 + 15×1,53 + 3,58 + 0,45 + 14,93 ≈ **$76/đơn** → ≈ **$7,6/bo khi lô 10**, ≈ **$1,5/bo khi lô 50** (ước tính).
- **Chưa có:** giá PCB trần, giá linh kiện (trang LCSC không hiện giá khi tra), phí ship/thuế VN, thời gian gia công → `TODO` chạy báo giá thật trên jlcpcb.com khi có file Gerber/BOM.
- Rủi ro: tự thiết kế **mạch sạc/bảo vệ Li-ion** (sai là cháy); bố trí anten (vùng cấm đồng dưới anten module); sai footprint = hỏng cả lô; 1 vòng sửa mất thêm 1 đơn + ship; thiếu hàng LCSC. → Chỉ làm khi bo nền (khuyến nghị chính) đã chạy thật ≥ 1 học kỳ, và vẫn có thể giữ **module sạc mua sẵn** cắm lên PCBA để tránh tự vẽ mạch Li-ion.

### 6. Tận dụng CyberBrick XA003 (ESP32-C3) trong bộ ZK003
- Có: lõi 22×27 6 g + bộ thu XA004 29×30, 2 motor 1 A/cổng, 4 servo, vào 7,4–12,6 V (2S) – số từ PDF hãng đã ghim (`docs/component-dimension-sources.md`, `maker/cyberbrick-car/CLAUDE.md`).
- Hạn chế: chỉ **2 motor** (đủ cấp 1, thiếu cấp 2); C3 **không PCNT** (encoder đếm bằng ngắt); chân GPIO lộ ra ít, sơ đồ chân dành cho shield chưa rõ (`TODO`); firmware hiện tại viết cho S3 (RMT 4 kênh, chân GPIO) → phải port; mã nguồn CyberBrick có giấy phép giới hạn trong hệ MakerWorld/Bambu (`docs/COMMUNITY.md`) → firmware STLab phải tự viết, không chép mã hãng.
- Dùng hợp lý (suy luận): **mẫu thử nhanh khối motor/servo cấp 1** hoặc bài lớp lớn về RC, **không** làm ruột sản phẩm chính (số lượng bộ ZK003 có hạn, không đọc ID cổng RJ45 sẵn).

### Diện tích ước tính (cấp 2, chỉ mặt bo)
| Hiện tại | mm² | Sau gộp (bo nền) | mm² |
|---|---|---|---|
| DevKit 62,7×25,4 | 1 593 | DevKit (giữ) hoặc WROOM 25,5×18 | 1 593 / 459 |
| 2 × L9110S 28×22 | 1 232 | 2 × DRV8833 (IC 5×6,4 + linh kiện phụ, `TODO`) | ~200 |
| 4 × RJ45 ra chân 33×27 | 3 564 | 4 × jack hàn thẳng (`TODO` đo) | `TODO` |
| CN3302 35,6×17 | 605 | IP2326 module (`TODO`) | `TODO` |
| LM2596 ~43×21 | 903 | D24V22F5 17,8×17,8 | 317 |
| **Tổng** | **~7 900** | | `TODO` sau khi đo jack |

## An toàn pin Li-ion cho sản phẩm trẻ em
1. **Cân bằng cell là bắt buộc** với 2S sạc lặp lại: hiện cả BMS lẫn mạch sạc đều không cân bằng → cell yếu bị quá sạc dần. Trước khi có mạch cân bằng: giữ lịch đo B+–BM / BM–B− hàng tháng như `power-board-spec.md`.
2. Cell đang có **quấn lại vỏ, nhãn sai** (`power-board-spec.md`) – không đưa vào sản phẩm phát cho lớp; chỉ dùng cell chính hãng có datasheet.
3. Dòng sạc ≤ 1,0 A cho cell chưa rõ dung lượng; IC sạc phải có NTC (IP2326 có chân NTC) → đặt NTC chạm thân cell.
4. Cầu chì/PTC ngay sau P+, dưới dòng xả liên tục của cell; driver có hạn dòng (DRV8833) giảm tải cho cầu chì khi motor kẹt.
5. Khay pin bắt vít (bé không mở), nhựa PETG cách xa linh kiện nóng (buck, driver); không sạc qua đêm, cô trông khi sạc; công tắc OFF khi sạc.
6. Chống ngược cực ở đầu vào 5 V (D24V22F5 có sẵn; S9V11F5 không).
7. Bán/phát cho trường: tra chuẩn đồ chơi điện (IEC 62115) và pin (IEC 62133-2), quy chuẩn VN tương ứng – `TODO` chưa đọc.

## Câu hỏi chờ Tuan
1. Chọn hướng: **bo nền tự thiết kế hàn tay** (khuyến nghị) / Romeo ESP32-S3 cho hub cấp 2 / để nguyên module rời tới khi chốt số lượng?
2. Tuan có hàn được SMD cỡ HTSSOP (DRV8833) và module WROOM không, hay bo nền chỉ dùng module cắm (DRV8833 dạng module, DevKit header)?
3. Đổi mạch sạc CN3302 → loại **có cân bằng** (IP2326 có nối cân bằng, hoặc BMS 2S có cân bằng) được không?
4. Giữ **2S cho cả cấp 1 và cấp 2**, hay cấp 1 thử 1S + boost cho đơn giản?
5. Dự kiến số lượng: 10 hay 50 bộ? (quyết định có đáng PCBA không)
6. Nếu làm bo nền: cho phép **hàn jack RJ45 thẳng lên PCB** (đổi quyết định 2026-12-04 "dùng mạch ra chân bán sẵn") không? Nếu có, đo giúp jack RJ45 90° đã mua (rộng × sâu × cao, khoảng chân) để tính diện tích bo nền.
7. XA003 trong ZK003: chỉ để mẫu thử/bài RC, đúng ý Tuan không?
