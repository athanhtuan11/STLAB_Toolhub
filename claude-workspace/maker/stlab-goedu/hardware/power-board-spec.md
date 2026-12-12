# Board pin riêng STLab – đặc tả v0

**Đã chốt (Tuan 2026-12-02):** Tuan để Claude chọn 2S2P/2S1P → **Claude chọn 2S1P** (2 × 18650 nối tiếp); board **kiểu A –
mang module, tự hàn tại lab**; cell **mua mới**. Lý do 2S1P: 1 cell 18650 chính hãng 2500–3500 mAh đã gấp 3–4 lần pin
PC003 800 mAh; khối pin nhỏ + nhẹ hơn cho tay bé (4 cell ~gấp đôi khối lượng – TODO cân cell thật); không phải ghép song
song (bỏ rủi ro lệch cell); BMS/cân bằng đơn giản. Cần chạy lâu hơn thì nâng 2S2P trên cùng board (chỉ đổi khung pin).


Tuan 2026-12-02: pin CyberBrick 800 mAh quá nhỏ → **ghép song song** để tăng dung lượng, vẫn làm **1 board pin riêng tự
đóng** (lắp ráp tại lab). Hiểu là: bộ pin 18650 2S (bản đầu hiểu là 2S2P; đã chốt **2S1P**)
trên 1 board gom hết mạch. Số liệu có nguồn: `docs/preschool-fit-sources.md` mục 5.

## An toàn (đọc trước)
- 18650 chập mạch không cầu chì → dòng hàng chục A, cháy. **Cầu chì ngay sau P+ của BMS**, trước mọi nhánh.
- 2 cell **cùng hãng, cùng mã, cùng lô, cùng điện áp** (lệch ≤ 0,05 V – TODO nguồn) trước khi nối (nâng 2S2P sau này: cả 4 cell như vậy); nối
  bằng **lá niken hàn điểm** hoặc cell có tab sẵn – **không hàn mỏ hàn vào thân cell**. Không dùng cell tháo pin laptop.
- **Không ghép song song 2 pin CyberBrick PC003** hay pin STLab với PC003 khi đang khác mức sạc (dòng cân bằng lớn).
- Cô sạc, có người trông, không qua đêm, khay chống cháy; công tắc OFF khi sạc (v1). Hộp pin bắt vít, bé không mở.

## Sơ đồ khối
```
2×18650 (2S1P) ─ BMS 2S cân bằng ─ P+ ─ cầu chì ─ công tắc ─┬─ 7,4 V → 2× giắc XH2.54 (tương thích CyberBrick PC003/XA007)
                    │                                          └─ mạch 5 V (Pololu S9V11F5, 1,5 A) → giắc 5 V bộ não ESP32/UNO
                    └─ mạch sạc USB-C 2S (IP2326) vào P+/P−
LED: đang sạc / đầy (của module sạc), LED nguồn sau công tắc.
```

## Hai cách làm board (Claude khuyến nghị A)
| | **A – Board mang module (khuyến nghị v1)** | B – Mạch in SMD gộp hết |
|---|---|---|
| Là gì | 1 PCB 2 lớp (hoặc bo đục lỗ v0) có chân cắm/hàn sẵn chỗ cho: module sạc IP2326, module BMS 2S, S9V11F5, đế cầu chì, công tắc, giắc XH2.54, giắc 5 V | IC IP2326 + HY2120 + HY2213 + MOSFET + buck trên 1 bo, đặt gia công dán linh kiện |
| Gọn | Gọn: 1 bo, dây ngắn cố định, ngoài chỉ thấy USB-C + công tắc + giắc | Gọn nhất |
| Tự đóng tại lab | Được (hàn xuyên lỗ), thay từng module khi hỏng | Khó (linh kiện dán), phải đặt gia công |
| Rủi ro | Phụ thuộc module chợ (TODO soi chip + đo) | Tự thiết kế mạch nguồn Li-ion – rủi ro cao, cần đo kiểm kỹ |

## Thông số (có nguồn / TODO)
- Sạc: IP2326 – vào 4,5–9,5 V USB-C, sạc 2S 8,4 V, 0–1,5 A đặt bằng ISET (datasheet V1.11). TODO: module có cấp tải khi sạc không.
- BMS: HY2120 bản **CB/FB** (quá sạc 4,28/4,30 V, quá xả 2,90 V mỗi cell – DS-HY2120-V15) + cân bằng HY2213 (TODO ngưỡng).
  TODO dòng cắt thật của module (đo).
- 5 V: **S9V11F5** (Vin 2–16 V, 1,5 A khi Vin ≥ 5 V) – dùng chung với xe; cần nhiều hơn → D24V22F5 (2,5 A).
- Cầu chì: TODO dòng (> tải liên tục, < dòng cắt BMS, < dòng xả liên tục của cell) – cần đo dòng motor/servo CyberBrick.
- Cell (mua mới): tiêu chí – 18650 **chính hãng có datasheet** (Samsung, LG, Molicel, Panasonic/Sony-Murata), 2 cell
  **cùng mã, cùng lô**, có tab hàn sẵn nếu được; dung lượng 2500–3500 mAh; dòng xả liên tục ≥ cầu chì (TODO sau khi đo
  dòng motor/servo). Ví dụ phổ biến (TODO đối chiếu datasheet hãng trước khi mua): Samsung INR18650-25R, LG INR18650-MJ1.
  Cẩn thận cell giả/tái quấn: mua nơi uy tín, cân khối lượng (~45 g – TODO theo datasheet), đo áp khi nhận.
- Cơ khí: board + 2 cell nằm trong **khối pin in 3D** có núm LEGO trên nóc (form-spec), nắp vít, lỗ USB-C + công tắc
  cho cô; giắc ra XH2.54. Kích thước khối: TODO sau khi đo module thật + khung 2S1P.


## Hàng đã về (2026-12-06): cell "IRC18650H" + BMS "JH-886108 V1.0 2S"
### Cell – đối chiếu datasheet Molicel ICR18650H (E-One Moli Energy, bản 2005/1 + bản V5 2011)
| Thông số | Datasheet | Ghi chú |
|---|---|---|
| Hóa học | LiCoO2 / graphite | cell laptop đời cũ |
| Dung lượng | điển hình 2200 mAh, tối thiểu 2100 mAh | 2S1P ≈ 7,4 V × 2,1 Ah ≈ 15,5 Wh |
| Áp danh định / sạc đầy / cắt xả | 3,7 V / 4,2 V ± 0,05 V / 3,0 V | |
| Dòng sạc | khuyến nghị < 1250 mA (bản 2011 ghi < 2,2 A) | **lấy 1,0–1,25 A** |
| Dòng xả tối đa | 5,0 A (≤ 45 °C), 4,0 A (≤ 60 °C) | cầu chì phải < 4 A |
| Nhiệt độ | sạc 0–45 °C, xả −20–60 °C | |
| Kích thước tối đa | Ø18,40 × 65,15 mm (bản 2011: 65,2) | số vẽ khung: Ø18,4 + 0,2 khe, dài 65,2 + lò xo/lá niken (TODO đo) |
| Khối lượng tối đa | 47,1 g (bản 2011: 47,5 g) | |
| Bắt buộc | hãng ghi: pack nhiều cell **phải có thiết bị chống quá dòng (PTC hoặc cầu chì nhiệt)** + mạch bảo vệ | cầu chì sau P+ (đã có trong sơ đồ) |

**Cảnh báo nguồn gốc:** ICR18650H là mã cell laptop đã ngưng sản xuất từ lâu; vỏ in "IRC" (đảo chữ so với "ICR") → có thể là cell tháo pin cũ hoặc hàng nhái dán nhãn.
Kiểm khi nhận, **cell nào trượt 1 mục thì loại** (không dùng cho bé):
1. Nhìn: vỏ co không rách/phồng, đầu + không móp, không gỉ, không dấu hàn cũ (dấu lá niken cắt = cell tháo pack).
2. Đo áp mở mạch: 3,0–4,2 V. **< 2,5 V → loại** (đã xả sâu, nguy cơ chập trong khi sạc lại).
3. Cân: 40–47,5 g (TODO: cell nhái thường nhẹ hơn hẳn – cân xong ghi số vào đây).
4. Sạc 1 cell riêng bằng sạc đơn 4,2 V / 1 A có người trông → xả đo dung lượng (máy test có sẵn thì dùng): **< 1700 mAh (~80 % tối thiểu) → loại**; nóng bất thường khi sạc → loại.
5. Để 7 ngày sau khi sạc đầy: áp tụt > 0,1 V → loại (tự xả cao).
6. Ghép đôi 2 cell cùng dung lượng (lệch ≤ 5 %) và cùng áp (lệch ≤ 0,05 V) trước khi nối.

**Soi ảnh Tuan gửi 2026-12-06 → cell QUẤN LẠI VỎ (không chính hãng):** nhãn ngoài "IRC18650H · FM-Li-ion HH1979 · 3,7 V/4,2 V **3500 mAh**"
(ICR18650H thật chỉ 2100–2200 mAh → nhãn sai); 1 cell khác nhãn "Panasonic · Christ 1138" (không phải cách ghi mã của Panasonic);
đầu + lộ lớp vỏ đen bên dưới nhãn xanh. → Dung lượng/tuổi thật **chưa biết**; số datasheet Molicel ở trên chỉ để tham khảo.
**Bắt buộc qua đủ 6 bước kiểm** mới đưa vào khối cho bé; dùng giới hạn an toàn: sạc ≤ 1,0 A, xả ≤ 3 A (TODO chỉnh theo kết quả đo dung lượng).

### BMS "JH-886108 V1.0 2S" – soi ảnh 2026-12-06 (tra web không ra mã này)
- Linh kiện: 1 IC bảo vệ 6 chân (U1, SOT-23-6 – TODO đọc chữ trên chip bằng kính lúp) + R1–R4 + 1 tụ + **6 MOSFET SOP-8 in "8205A"** (mắc song song để chịu dòng).
- **Chỉ bảo vệ** (quá sạc / quá xả / quá dòng / chập) – **KHÔNG có điện trở cân bằng** → không cân bằng cell; **không có mạch sạc**.
- Pad: đầu trên 1 lá niken = **BM** (điểm giữa 2 cell); đầu dưới **B+ / B−** (lá niken sẵn) + **P+ / P−** (pad hàn dây ra).
- Kiểu bo dài hẹp đặt **trong rãnh giữa 2 cell nằm cạnh nhau** (pack 2S kiểu "bánh mì"). **Tuan đo 2026-12-06: 10 × 45 × 2 mm** (dày kể cả linh kiện). TODO: dài + rộng lá niken.
- TODO: ngưỡng quá sạc/quá xả, dòng cắt (phụ thuộc IC – đọc chữ chip rồi tra datasheet IC).

- 2026-12-06 Tuan đang mua **mạch sạc 2S 4A** (Tuan đính chính: sạc, không phải BMS). ⚠️ 4 A gấp ~3 lần dòng sạc khuyến nghị của cell (≤ 1,25 A; cell quấn lại vỏ → đặt ≤ 1,0 A).
  Chỉ dùng nếu **chỉnh được dòng sạc** (biến trở / điện trở đặt dòng) xuống ≤ 1 A – TODO khi hàng về: chip, cách đặt dòng, áp vào, kích thước bo, đo dòng sạc thật bằng đồng hồ.
  Tuan 2026-12-06: trang bán ghi **vào USB-C, dòng sạc 2,2 A**, không nói chỉnh được. 2,2 A > khuyến nghị ≤ 1,25 A (datasheet 2005) và cell quấn lại vỏ chưa rõ dung lượng → **chưa dùng ở 2,2 A**.
  Hướng xử lý: (1) soi chip trên bo → nếu dòng đặt bằng điện trở thì đổi điện trở xuống ~1 A; (2) nếu không đổi được: chỉ cắm sạc 5 V 1 A (5 W) – công suất vào giới hạn dòng sạc ~0,5 A
  (5 W × ~0,9 / 8,4 V – ước tính, **TODO đo thật**: module có thể kéo quá sức sạc rồi chập chờn).

### Chốt 2026-12-06 (Tuan) – CẬP NHẬT: pin NẰM TRONG bộ não (bộ não v0.2 chồng 2 tầng, khay pin dưới); 2 dòng dưới về khối riêng + XH2.54 không còn dùng.
- **Khối pin riêng** (không gộp vào bộ não): tách cell khỏi L9110S/ESP32 nóng; pin hỏng chỉ thay khối pin.
- Dây pin → bộ não: **XH2.54 2P** (Tuan có sẵn), cô cắm, giắc giấu trong rãnh khối. **Không dùng RJ45 cho pin** – phích giống cổng khối, bé cắm nhầm thì 7,4–8,4 V vào chân 5 V/GPIO.
  TODO: đối chiếu dòng định mức XH với datasheet JST (nhớ ~3 A với dây 22 AWG – chưa kiểm); dây 22 AWG.
- Bố cục dự kiến: 2 cell nằm cạnh nhau, BMS 10 × 45 trong rãnh giữa 2 cell, mạch sạc + công tắc 1 đầu, dây XH ra 1 bên. Vẽ khi có kích thước mạch sạc.

### Hệ quả cho khối pin
- Không cân bằng → 2 cell phải **ghép đôi kỹ** (dung lượng lệch ≤ 5 %, áp lệch ≤ 0,05 V) và **mỗi tháng đo áp B+–BM, BM–B−**: lệch > 0,1 V → tháo sạc riêng từng cell. Chừa lỗ đo trong khối (TODO vị trí).
- Cần **mạch sạc 2S CC/CV 8,4 V** riêng, dòng sạc đặt **≤ 1,0 A** (cell chưa rõ dung lượng). Hai cách: (a) module sạc USB-C 2S (IP2326, đặt ISET ~1 A) trong khối – cô cắm sạc điện thoại;
  (b) cục sạc 2S 8,4 V 1 A ngoài + jack DC – khối gọn hơn. Cả 2 đều đi vào **P+/P−** để BMS vẫn bảo vệ quá sạc.
- Cầu chì sau P+: < 3 A (giới hạn xả an toàn ở trên) – TODO chốt sau khi đo dòng motor/servo thật.

## Bước tiếp
1. Khi Tuan mua module (sạc IP2326, BMS 2S, S9V11F5, đế cầu chì, công tắc, giắc XH2.54) → đo kích thước thật → vẽ board mang module (PCB 2 lớp hoặc bo đục lỗ v0) + khối pin in 3D.
2. Đo dòng motor/servo CyberBrick → chốt cầu chì.

## Soi ảnh 2026-12-12 (Tuan gửi ảnh)
- BMS JH-886108: 6 × **8205A** (MOSFET kép, mã lô 2530) song song; IC bảo vệ **U1 SOT-23-6** chữ đọc "262C…" – **không chắc, TODO chụp lại**; R4 = 202 (2 kΩ). Lá niken B−, B+, **VC** (điểm giữa 2 cell); ra tải P−/P+. Chỉ 1 IC → **không cân bằng**.
- Mạch sạc: IC **CN3302**, MOSFET AO4468, diode SS34, cuộn 100, RCS = 2 × R050 song song; vào USB-C (VIN/GND), ra BAT/GND, LED CR/OK, 4 lỗ góc; 35,6 × 17 × 4,1 (USB-C lồi 1,7). **Không cân bằng cell.** Dòng sạc theo RCS – TODO tra datasheet CN3302 (Consonance) rồi tính RCS cho ≤ 1 A.
- Cell đang có: Ø17,3 × 65,3 (nhỏ hơn 18650 chuẩn) – Tuan tự kiểm từng cell trước khi lắp (2026-12-12).
