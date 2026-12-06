# Bước 0 – Bản mẫu giáo, vòng 2 (5–6 tuổi): bộ gạch STLab + khối điện tử jack RJ45 + app iPad

> **Tuan chốt 2026-12-04:** (1) **không cần tương thích LEGO** – STLab tự phát triển hệ gạch riêng, chỉ học **concept** của LEGO Education
> (WeDo 2.0 / SPIKE Essential: gạch + bộ não + khối điện tử cắm cáp + app kéo thả hình), không dùng tên/logo/hình nhân vật LEGO;
> (2) **khớp gạch STLab–STLab: núm Ø5,10 + ống đáy Ø6,50** (fit-library `stlab-brick-stud` / `stlab-brick-tube`, verified);
> (3) **jack đổi RJ12 → RJ45 (8P8C)** – xem mục 3. Các chỗ ghi "tương thích LEGO" / "RJ12" bên dưới là ghi chú cũ, theo khối này.

Tuan duyệt vòng 1 (2026-12-02) và chốt: kết nối **kiểu LEGO WeDo 2.0** (gạch System bước 8 mm + Technic, khối điện tử cắm cáp); làm **cả 3 mô hình**; **bé tự cắm jack, jack bắt buộc 1 chiều**; in đơn sắc từng part, màu thoải mái; làm song song **bộ não UNO**; trường không có Duplo/LEGO nên **STLab tự in đủ bộ**, tương thích LEGO là điểm cộng; cô giáo luôn giám sát nên được dùng chi tiết nhỏ.
Bản vòng 1 (stud 16 mm kiểu Duplo): `backup/20261202-v1/`. Ảnh vòng 2: `contact-sheet.png`, `concepts/model-*.png`, `mockups/m1…m5`. Nguồn dựng: `make_models.py` (Blender), `make_mockups.py` (PIL).
Không đổi CAD/code/firmware có sẵn. `TODO` = chưa có nguồn/chưa đo, không bịa số.

## 1. Ngôn ngữ hình khối
**Gạch nhựa kiểu LEGO, khối điện tử to bo tròn màu theo chức năng, nối bằng cáp có jack 1 chiều** – 3 từ khóa: **gọn – chắc – cắm là hiểu**.

### 1.1 Khớp gạch tương thích LEGO System/Technic
- **Số đã có nguồn (fit-library `ddw-kart/technic-pin-printed`, mẫu cộng đồng DDWMAKER, tác giả in + chạy thật, Bambu A1 mini 0,4 lớp 0,2 PLA):** bước **8 mm**, dày khung 8 mm; lỗ xuyên **Ø4,92** (chốt **Ø4,6**, hở 0,32); bậc lõm **Ø6,1** sâu ~0,9 (biến thể 0,7) ở 2 mặt; chốt in nằm ngang, đầu có ngạnh Ø5,84 + khe xẻ dọc 2,4–3,0 để bóp lọt lỗ; dài 15,7. **Lưu ý:** nguồn dùng PLA; STLab in PETG → độ co khác, **phải in thử** (quy tắc `maker/CLAUDE.md`: lỗ = thật + 0,2 mm là điểm xuất phát, số đã in chạy thật giữ nguyên).
- **2026-12-04 CHỐT số gạch STLab: núm Ø5,10 (cao 1,8), ống đáy Ø6,50 / trong 4,8, vách 1,2 + gân 0,7 đủ, khe 0,1/bên, bước 8, tầng 9,6** – fit-library `stlab-brick-stud` / `stlab-brick-tube`. (Số ghép LEGO thật để tham khảo: núm 4,95 / ống 6,45 – `lego-stud` / `lego-antistud`.)
- ~~Số stud/ống đáy: fit-library CHƯA có~~ → không tự đoán. Ảnh vòng 2 dùng **số danh nghĩa công khai chỉ để vẽ concept** (bước 8,0; tầng gạch 9,6; stud Ø4,8 cao 1,8; tấm 3,2) – **không dùng làm số ép in**. **TODO lấy số ép:** tìm mẫu gạch tương thích LEGO cộng đồng đã in chạy thật → `measure_features` → vào fit-library; đồng thời in bàn thử độ ép (4 độ ép) và thử với 1–2 viên LEGO thật. Kỳ vọng thấp về dung sai: LEGO chính hãng rất chặt, **tương thích LEGO chính hãng chưa chắc**; ưu tiên **các gạch STLab ghép với nhau chắc**.
- Khối điện tử tính theo **bội 8 mm** (tầng 9,6): bộ não 48 × 48 × 38,4 (6×6 stud × 4 tầng), khối bánh 64 × 32 × 38,4, khối servo 48 × 32 × 38,4, khối đèn 32 × 32 × 19,2, khối motor 32 × 32 × 57,6.
- Bo cạnh ngoài khối điện tử 1,6 mm; gạch thường theo mẫu LEGO; thành vỏ ≥ 1,6 mm (đủ cho in 4 đường 0,4); nóc khoang rỗng phía dưới làm **vòm/vát 45°** hoặc có gân đỡ để không cầu > 15 mm; mép đáy vát 0,8 mm; không support.
- **Mối ghép khối điện tử với gạch:** khối điện tử là hộp có đáy rỗng + stud nóc **y như gạch** → cắm lên đế/đặt cạnh nhau bằng stud; chốt Technic dùng cho khối điện tử cần cố định (khối bánh vào khung): **chốt liền khối** gắn vào khối (đúc chốt ngạnh Ø4,6 lên vỏ, lỗ Ø4,92 bên gạch) để **không có chốt rời** nếu thử in được; không thì chốt rời có đầu to (xem 1.2).

### 1.2 Rủi ro chi tiết nhỏ (bé 5–6 tuổi, có cô giám sát – Tuan chấp nhận)
| Rủi ro | Cách giảm |
|---|---|
| Gạch 1×1, 1×2, chốt Technic Ø4,6 × 15,7 nuốt/nhét mũi được (ảnh `model-parts.png`: gạch đỏ 1×1, 3 chốt đen nhỏ) | khối điện tử **to** (bội 32–64 mm, không nuốt được); gạch nhỏ để trong **kho cô giữ**, bộ học sinh ưu tiên gạch ≥ 2×4; chốt **liền khối** hoặc chốt **đầu nấm to** (Ø22 trong ảnh, màu sáng dễ thấy) |
| Mất chi tiết sau giờ học | **khay có ô hình bóng** từng loại + **đếm chi tiết sau giờ học** (ghi vào hướng dẫn lắp ráp, mục lưu ý của cô giáo); túi đếm sẵn mỗi nhóm |
| Dây quấn cổ/ vướng | dây jack ngắn **20–30 cm**, bắt buộc trong khay khi không dùng; TODO đối chiếu giới hạn dây trẻ nhỏ (EN 71-1) nếu cần |
| Pin Li-ion 7,4 V | bé **không mở/ không sạc**: khối pin nắp bắt vít M2.5 giấu, tua vít chỉ cô giữ |
| Nam châm | **không dùng** ở v1 |

## 2. Khối điện tử – linh kiện thật của bộ CyberBrick Ultimate (ZK003; nội dung theo cửa hàng, **TODO đối chiếu hộp thật**; bbox từ `components.yaml`)
| Khối | Cỡ vỏ (đề xuất) | Bên trong | Mặt ngoài |
|---|---|---|---|
| **Bộ não** (vàng) | 48 × 48 × 38,4 | XA003 + shield thu XA004 (29,0 × 22,6 × 30,0) + **bo jack** (TODO vẽ) | 4 ổ jack RJ12 màu theo chức năng ở mặt sau (2×2); nắp đáy bắt vít M2.5; khe thoát nhiệt ≥ 0,8 mm |
| **Khối bánh** (xanh dương) | 64 × 32 × 38,4 | motor LA024 + hộp số (12,0 × 52,2 × 15,5) + bo nhận dạng | 1 jack ở mặt sau; bánh Ø40 (trong ảnh) gắn cố định bằng vít giấu sau nắp bánh – TODO trục thật |
| **Khối servo** (xanh dương) | 48 × 32 × 38,4 | servo PG001/PG002 (46,9 × 12 × 30,8) | 1 jack; đĩa xoay Ø30 trên trục (horn 40T, vít horn giấu); cánh/đuôi cắm vào đĩa bằng stud |
| **Khối đèn** (tím) | 32 × 32 × 19,2 | LED WS2812 / hub XA006 | chao trắng mờ mỏng 0,8 mm (TODO thử ánh sáng); 1 jack |
| **Khối motor** (xanh dương) | 32 × 32 × 57,6 | motor LA024/N20 | 1 jack; trục + cánh quạt |
| **Pin** (trong bộ não, Tuan 2026-12-06) | khay dưới bộ não v0.2 10×10 núm × 8 tấm | 2S1P 18650 + BMS JH-886108 + mạch sạc 2S (power-board-spec) | **khối riêng** (Tuan 2026-12-06), kín, nắp vít giấu, lỗ thoát nhiệt; dây ra bộ não **XH2.54 2P** (không dùng RJ45 – chống cắm nhầm 7,4 V vào cổng khối), cô cắm |
Số lượng giới hạn của 3 bộ ZK003: 12 XA003, **6 shield thu (6 bộ não có cổng)**, 12 motor, 3 servo 180°, 6 servo 360°, 6 pin → cún vẫy đuôi tối đa 3 con; còn lại cần bo UNO (mục 4).

## 3. Jack – học sinh tự cắm, bắt buộc 1 chiều

### 3.0 Chốt 2026-12-04: **RJ45 (8P8C)** thay RJ12
- Lý do: Tuan có sẵn kìm bấm RJ45; đầu đực, cáp, jack hàn mạch RJ45 dễ mua hơn hẳn RJ12 (tra Shopee/Lazada 2026-12-03 gần như không có đầu 6P6C/cáp dẹt 6 lõi);
  vẫn 1 chiều + có lẫy; 8 chân → nhân đôi chân nguồn.
- Cáp: **cáp mạng Cat5e/Cat6 bấm thẳng T568B ở cả 2 đầu** (straight); dây khối 20–30 cm. Bấm xong **đo thông mạch 8 chân** trước khi cắm.
- Jack cái: RJ45 hàn mạch cắm ngang **không biến áp (no magnetics)** – loại có biến áp sẽ chặn nguồn DC. **TODO đo jack mua về** (rộng × cao × sâu, lỗ chân) rồi mới vẽ khe vỏ.
- **An toàn – cắm nhầm vào thiết bị mạng (mới so với RJ12):** phích STLab cắm vừa cổng LAN của router/máy tính/switch.
  - Cổng LAN thường có biến áp cách ly → 5 V của STLab vào đó khó gây hỏng, nhưng **không cắm thử**.
  - **Switch/injector PoE có thể đẩy 44–57 V** vào cáp: PoE chuẩn 802.3af/at chỉ cấp khi thấy điện trở nhận dạng ~25 kΩ giữa 2 cặp dây;
    **PoE thụ động (24/48 V luôn bật)** thì cấp ngay → có thể cháy khối. Biện pháp: (a) **không để điện trở 15–33 kΩ giữa các cặp** (chọn giá trị ID ngoài khoảng này – TODO kiểm khi vẽ mạch);
    (b) mỗi cổng có **PTC + TVS 5 V** (đã có ý ở 3.3); (c) cáp STLab **màu riêng + nhãn "chỉ cắm khối STLab"**; (d) ghi vào hướng dẫn cho cô: không cắm cáp/khối STLab vào ổ mạng.
- Bảng chân 8P8C (**Tuan chốt 2026-12-06**: motor ra chân 7 + 8, chân 6 chỉ cho tín hiệu GPIO) – nguồn và GND đi 2 dây để giảm sụt áp:
  | Chân (T568B) | Dùng cho |
  |---|---|
  | 1, 2 (cặp cam) | +5 V cổng (2 dây song song), qua PTC + công tắc bộ não |
  | 3 (xanh lá trắng) | ID (điện trở nhận dạng trong khối, xuống GND) |
  | 4, 5 (cặp xanh dương) | GND (2 dây) |
  | 6 (xanh lá) | SIG_A: servo PWM / LED DIN / nút (GPIO bộ não – **không bao giờ nối đầu ra driver motor**) |
  | 7 (nâu trắng) | MOT_A: đầu ra L9110S (motor dây 1) |
  | 8 (nâu) | MOT_B: đầu ra L9110S (motor dây 2) – cặp nâu xoắn đôi cho dòng motor |
- Lý do tách: nếu motor + nằm chung chân 6 với GPIO thì cắm nhầm khối hoặc lỗi firmware có thể đẩy 7,4 V từ L9110S vào GPIO 3,3 V → hỏng chip.
  Khối không phải motor để chân 7/8 hở; khối motor để chân 6 hở.
- Điện trở ID (**chốt 2026-12-06**, kéo lên 10 kΩ → 3,3 V trong bộ não; mọi giá trị nằm ngoài 15–33 kΩ chống PoE):
  | Khối | R ID | Áp ADC lý thuyết (V) |
  |---|---|---|
  | servo | 1 kΩ | 0,30 |
  | nút chạm | 2,2 kΩ | 0,60 |
  | đèn | 4,7 kΩ | 1,05 |
  | motor | 10 kΩ | 1,65 |
  | (không cắm) | – | 3,3 |
  TODO: đo ADC thật từng khối rồi chốt ngưỡng trong firmware (điện trở 1 %).
- Bảng 3.1–3.2 bên dưới (RJ12) giữ để tham khảo.
### 3.1 Phương án (khuyến nghị RJ12 / 6P6C)
| Loại | 1 chiều? | Khóa | Kiếm ở VN, giá | Tiền lệ | Nhận xét |
|---|---|---|---|---|---|
| **RJ12 (6P6C), kiểu mBot RJ25** ★ | **Có** – thân phích bất đối xứng, ổ có khuyết kheo; cắm ngược không vào | **Có** – lẫy | rất phổ biến (cáp + jack hàn PCB), **rẻ – TODO báo giá** | Makeblock mBot (RJ25); **TODO kiểm bản gốc Makeblock** | 6 chân đủ nguồn + tín hiệu; phích to đủ cho tay bé; chắc, không nuốt (gắn dây). Đổi lại: phải làm bo adapter SH1.0/header → RJ12; lưu ý dùng **cáp 6P6C thẳng (straight)**, cáp điện thoại tay nghe thường đảo chân (**TODO đo thông mạch**); phích RJ cũng lọt vào cổng LAN RJ45 |
| Cáp Powered Up/WeDo (LEGO) | Có | Có | **không mua rời được**, TODO nếu in vỏ + lò xo tiếp điểm | chính hãng | quá tốn công |
| Grove 4 chân | Có (then) | Không (ma sát) | có ở VN | Seeed | phích nhỏ 2,0 mm dễ hỏng, thiếu chân cho motor |
| SH1.0 / XH2.54 của kit | Có | Không | có sẵn trong kit | CyberBrick | phích rất nhỏ, dễ gãy; **chỉ dùng bên trong khối** |
| **Jack 3,5 mm (TRS)** | **Không** (đối xứng quanh trục) | Không | rẻ | – | **loại**: cắm xoay được, đầu chạm có thể chập nguồn |
| **USB-C** | **Không** (2 chiều) | – | – | – | **loại** theo yêu cầu 1 chiều |
**Ổ jack vẽ trên ảnh**: khung màu 16 × 13 mm, miệng đen 10,6 × 7,6, **khuyết kheo ở trên** (hướng 1 chiều), 6 chân vàng; kích thước thật theo datasheet jack mua (**TODO**), cửa sổ vỏ in phải khoét theo jack đó. Mặt sau bộ não: 2×2 ổ; mỗi khối ngoại vi: 1 ổ. Cáp màu theo chức năng nối ổ cùng màu (xanh dương = chuyển động, tím = đèn).

### 3.2 Chân tín hiệu/nguồn – **đề xuất STLab, TODO xác nhận bằng mạch** (chưa có số dòng trong `components.yaml`: XA004 dòng motor là TODO)
| Chân | Dùng cho |
|---|---|
| 1 GND | chung |
| 2 +5 V cổng | nguồn cho servo/đèn/bo nhận dạng; **qua cầu chì tự phục hồi (PTC) + công tắc bật theo lệnh bộ não** |
| 3 ID | điện trở nhận dạng nằm trong khối ngoại vi (bánh/servo/đèn…) → bộ não đọc ADC |
| 4 SIG_A | servo PWM / LED DIN / motor + |
| 5 SIG_B | motor − (loại khối bánh/motor) / phụ |
| 6 dự phòng | – |
Số khác Makeblock mBot (TODO so datasheet Makeblock) → **không dùng chung với Makeblock**, tránh cắm nhầm thiết bị hãng khác.

### 3.3 An toàn khi bé cắm
- Điện áp: pin kit 7,4 V (≤ 50 V, điện áp cực thấp); cổng 5 V. Chân motor chỉ có điện **sau khi bộ não đọc ID = motor** → cắm nhầm khối vào cổng không hợp thì **không cấp nguồn**, không cháy.
- Mỗi cổng 5 V có **PTC** (dòng giữ chọn theo dòng kẹt servo/motor thật: **TODO số**), điện trở nối tiếp 100–330 Ω (TODO) trên dây tín hiệu/ID để chịu chập.
- Cắm nóng được (không cần tắt máy); khóa lẫy; **không có đầu trần**, chân jack nằm sâu trong miệng.
- Pin Li-ion 7,4 V: bé không tiếp xúc; khoang kín có lỗ thoát nhiệt; BMS/cầu chì theo bộ pin kit (**TODO** kiểm bộ pin ZK003 có BMS không).
- Cô giáo tắt nguồn bằng công tắc XA007 khi hết giờ; app có nút Dừng đỏ luôn hiện.

## 4. Bộ não UNO – phương án rẻ (ảnh `model-uno.png`)
- Khối **10 × 8 stud × 4 tầng = 80 × 64 × 38,4** chứa **bo ESP32 dạng UNO** (kích thước UNO 68,6 × 53,3 mm – **TODO đo bo thật của trường**, chưa có trong components.yaml) + mạch điều khiển motor/servo (TODO chọn) + **bo jack cùng kiểu** (4 ổ RJ12 dọc mặt trước, dấu màu).
- **Cùng giao thức jack, cùng chân, cùng ID** → khối bánh/servo/đèn dùng chung cho cả 2 bộ não; app phân biệt bằng thiết bị (Wi-Fi).
- Đổi lại: nhiều dây bên trong, phải làm tấm bắt bo; không có đầu SH1.0 sẵn → cần bo adapter; nhưng **không bị giới hạn 6 bộ não** của ZK003.
- Còn nhiều bo ESP32 dạng UNO ở trường nên số lượng lớp không phải lo; XA003 còn dư (12 lõi) dùng thay thế ESP32 nếu có shield khác (TODO).

## 5. Ba mô hình (`concepts/`)
| | A – Xe | B – Cún vẫy đuôi | C – Quạt và đèn |
|---|---|---|---|
| Ảnh | `model-car.png`, `model-car-xray.png` | `model-dog.png` | `model-fan.png` |
| Gồm | đế 10×6, bộ não 6×6×4, mũi đỏ, 2 khối bánh 8×4×4 + bánh Ø40, mặt đen; chạy theo +x; **cáp xanh dương** từ jack bộ não tới jack khối bánh | đế 16×8, khối servo 6×4×4 + đĩa Ø30 + đuôi đỏ 2×10, bộ não = thân, đầu cam 4×4×4, tai; cáp xanh từ não tới servo | đế 10×8, bộ não, khối motor 4×4×6 + quạt 3 cánh + vòng chắn, khối đèn tím 4×4×2 + chao |
| Linh kiện kit | 2 motor + 1 shield thu | 1 servo 180° + LED | 1 motor + LED |
| Hay ở chỗ | thấy xe mình chạy, dạy tiến/lùi/quay | vẫy đuôi dạy lặp, thưởng cảm xúc | gió + đèn dạy bật/tắt/chờ |
| Rủi ro | khối bánh cao 38,4 nhìn "nặng" so với bánh Ø40 (TODO trục thật/ thử bánh to hơn) | đuôi mảnh dài 80 mm: dễ gãy – dày thêm ≥ 6 mm khi dựng CAD | cánh quạt: vòng chắn bắt buộc, cánh bo ≥ 3 mm; lực quạt TODO đo |
Khuyến nghị làm **B Cún trước** (1 servo, 1 cáp), rồi A, rồi C.

## 6. CMF (in đơn sắc từng part, nhiều màu thoải mái – Bambu PETG Basic, mặt dưới Textured PEI, Tuan tự lo cuộn)
- **Khối điện tử theo chức năng (cố định, trùng ô lệnh app):** Vàng = bộ não, Xanh dương = chuyển động (bánh, servo, motor), Tím = đèn/âm; **Đỏ** = nút Dừng / điểm nhấn an toàn.
- **Gạch cấu trúc:** Trắng, Xanh lá, Cam, Đỏ, Đen (mặt/lốp), Xanh da trời – tự do phối màu, bé chọn.
- Tên màu hãng: TODO khi mua cuộn (Tím chưa xác nhận trong Basic).
- Lốp Đen, nắp bánh Trắng; chao đèn Trắng mờ.

## 7. App iPad (xem `mockups/`)
Khổ ngang **1640 × 1140 (~4:3)**, iPad 10,9" ≈ 227 mm rộng (**TODO đúng đời máy**) → ≈ 7,2 px/mm: ô kho 190 px ≈ 26 mm, ô dải 150 px ≈ 21 mm, nút Chạy/Dừng Ø200 px ≈ 28 mm.
- **m1** chọn thiết bị bằng hình; **m2** lập trình xe S3 (dải 8 ô, chạm để thêm, Chạy xanh + Dừng đỏ); **m3** lập trình cún – dấu cổng ▲/✦ ở góc ô, và **dòng ổ jack** (ổ cùng màu với dây) nhắc bé cắm đúng; **m4** làm theo hình (thẻ thử thách, ô bóng mờ, ✓); **m5** thẻ giấy để cả nhóm xếp trước rồi 1 bé nhập vào iPad.
- **Nhận dạng khối qua chân ID** (mục 3.2) cho phép app **tự báo "đã nối" từng cổng** (đèn xanh cạnh ổ) – cần firmware (TODO).
- Kết nối: **Wi-Fi + WebSocket** (iPad Safari không có Web Bluetooth/Serial); S3 tự phục vụ app (`robot-<màu>.local`); CyberBrick XA003/UNO ESP32 cần firmware nói cùng `PROTOCOL.md` (TODO kiểm khả thi MicroPython); mDNS `.local` + quyền "mạng cục bộ" iPadOS cần thử trên máy trường (TODO).

## 8. Việc đã sửa sau khi xem ảnh (vòng 2)
- **Lỗi vòng 1 phát hiện khi dựng lại xe:** khung xe dài theo trục y nhưng bánh quay quanh y (xe chạy ngang) – vòng 2 xếp lại: đế dài theo +x, bánh hai bên, mặt xe hướng +x.
- Jack ban đầu bị khối bánh che (mặt −y) → dời sang **mặt sau −x**; thêm cáp xanh nối jack bộ não → khối bánh để nhìn thấy cách cắm.
- Ảnh `model-parts.png`: framing bị cắt, đã dời mục tiêu camera; quạt: vòng chắn giảm, đèn tím để lộ.
- Mockup: crop ảnh mô hình rộng hơn (không cắt đuôi cún), dòng ổ jack, chữ không tràn thẻ, hàng thẻ giấy không bị cắt.
- Lõi trong xray vẫn là hộp ước lượng từ bbox, **không phải STEP**; ổ jack trong ảnh là hình mô phỏng, chưa phải model jack thật.

## 9. Cần quyết (Tuan)
1. **Duyệt RJ12/6P6C 1 chiều** (khuyến nghị) và cho **mua thử** 10 jack PCB + cáp thẳng để thử lắp (TODO số lượng, giá).
2. **Bo adapter jack:** tự vẽ PCB nhỏ (đẹp, chắc) hay giai đoạn đầu dùng module breakout RJ12 + dây (rẻ, xấu, chỉ để thử).
3. **Mua 1–2 gạch LEGO thật** làm mẫu thử độ ép (tương thích LEGO chính hãng) hay chỉ cần STLab ghép STLab.
4. **Mô hình đầu:** B Cún (khuyến nghị) → A → C.
5. **UNO:** gửi 1 bo ESP32 dạng UNO của trường (hoặc báo model) để đo, và chọn mạch motor/servo (đề xuất sau).
6. **Pin:** pin 14500 7,4 V kín trong bộ não (cô sạc) – hay khối pin riêng.

## 10. Kỹ sư phải dựng (sau khi Tuan duyệt)
Bộ gạch tham số SolidCraft theo số ép lấy từ mẫu cộng đồng + bàn thử độ ép; khối bộ não 6×6×4 và UNO 10×8×4; khối bánh/servo/đèn/motor; cửa sổ jack theo datasheet jack thật; nắp vít giấu; bo jack + mạch nhận dạng (điện tử); cáp thẳng 6P6C; gate: thành ≥ 1,6, không cầu > 15 mm, kiểm lắp mọi cặp part (jack–cáp–khối), không đầu tiếp xúc hở.
