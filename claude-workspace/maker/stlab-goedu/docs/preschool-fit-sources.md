> **2026-12-02 Tuan đổi:** không làm khối pin 2S 18650 tự hàn – bộ não ESP32/UNO dùng chung pin CyberBrick PC003 (7,4 V) + công tắc XA007 + 1 mạch hạ áp 5 V. Mục 5 bên dưới giữ để tham khảo (số D24V22F5 và VIN UNO vẫn dùng).

# Nguồn thông số – bản mẫu giáo (gạch LEGO in FDM, UNO R3, jack RJ12, khối pin 2S)

Bối cảnh: `level-1-preschool/design/form-spec.md` (bước 0 vòng 2). Ngày tra: **2026-12-02** (mọi link dưới đây truy cập ngày này nếu không ghi khác).
Quy tắc: số nào chưa có nguồn hoặc nguồn mâu thuẫn → `TODO`, không đoán. Đây là **số tham khảo để dựng CAD + bàn thử**, chưa phải số đã in chạy thật trên Bambu A1 + PETG.

---

## 5. Khối pin riêng 2S 18650 (Tuan chốt 2026-12-02) – ưu tiên

### 5.0 Rủi ro an toàn Li-ion (đọc trước)
- **18650 là pin năng lượng cao**: chập mạch không cầu chì → dòng hàng chục A, dây nóng chảy, cháy. Phải có **cầu chì ngay sau cực + của bộ pin**, trước mọi thứ khác.
- **Hàn trực tiếp lên cell**: nhiệt làm hỏng van an toàn/lớp cách điện → **không hàn mỏ hàn vào thân cell**; dùng cell có hàn sẵn lá kẽm (tab) hoặc hàn điểm, hoặc hộp đế pin 2×18650 loại lò xo tốt. (TODO: Tuan chọn cách nối; done.land khuyên tránh đế lò xo cho dòng lớn của IP2326 – xem 5.2.)
- **2 cell phải cùng loại, cùng lô, cùng điện áp trước khi ghép** (thực hành chung, TODO nguồn số chênh lệch cho phép); BMS cân bằng chỉ bù lệch nhỏ (20–40 mA, mục 5.2).
- **Không sạc khi không có người lớn**, không sạc qua đêm trong lớp, sạc trên mặt không cháy (khay kim loại/gốm), xa vải/giấy. Pin phồng, nóng bất thường, có mùi → ngừng, cách ly.
- **Bé không mở, không sạc** (form-spec 1.2): nắp vít giấu, cổng sạc USB-C đặt ở mặt **chỉ cô tiếp cận** (đáy khối), có nhãn.
- Không dùng cell tháo từ pin laptop/cell trôi nổi không rõ dung lượng thật (TODO: Tuan chọn hãng cell + datasheet cell; dòng xả liên tục của cell quyết định cầu chì).
- Điện áp 2S tối đa **8,4 V** – điện áp cực thấp, không nguy hiểm giật; nguy cơ chính là **nhiệt/cháy**.

### 5.1 Sơ đồ đề xuất (khuyến nghị)
```
[cell1]-[cell2] ── BMS 2S có cân bằng (HY2120 + MOSFET, HY2213 cân bằng hoặc tương đương)
                     │ P+ / P−
                     ├── cầu chì (TODO dòng) ── công tắc nguồn (cô bật/tắt) ──┬── 7,4 V → bo motor/servo CyberBrick (XA004 cần ≥ 7,4 V danh định)
                     │                                                        └── buck 5 V (Pololu D24V22F5) → 5 V bộ não ESP32/UNO
                     └── mạch sạc USB-C tăng áp 2S (IP2326) nối vào P+/P− (sạc qua BMS)
```
- Sạc **qua cổng P+/P− của BMS** để BMS vẫn cắt khi quá sạc nếu mạch sạc hỏng (2 lớp bảo vệ).
- Ngắt tải khi sạc: TODO kiểm module IP2326 mua về có đường cấp tải khi đang sạc không (done.land không xác nhận pass-through). Khuyến nghị v1: **công tắc OFF khi sạc**.

### 5.2 Mạch sạc USB-C tăng áp 2S – IC Injoinic IP2326
| Thông số | Giá trị | Nguồn |
|---|---|---|
| Chức năng | IC sạc tăng áp đồng bộ cho 2S/3S, chọn 2S/3S bằng chân CON_SEL (để hở = 2S) | datasheet V1.11 (bản dịch máy, mục 4 Pin): https://www.laskakit.cz/user/related_files/ip2326-datasheet.pdf |
| Điện áp vào khuyến nghị | 4,5 – 5 – 9,5 V (min–typ–max) | datasheet V1.11 mục 6 (link trên) |
| VIN tuyệt đối | −0,3 – 25 V | datasheet V1.11 mục 5 |
| Dòng sạc | 0 – 1,5 A (đặt bằng điện trở ISET, chân ISET không được để hở) | datasheet V1.11 mục 6 + pin; done.land: ISET 0,75–1,5 A (120k–60k) https://done.land/components/power/powersupplies/battery/chargers/charge/powermanagementics/ip2326/ |
| Công suất | 15 W; hiệu suất 94 % (5 V vào, 8 V/1 A ra), 92 % (8 V/1,5 A) | datasheet V1.11 mục 1/3 |
| Điện áp sạc 2S | 8,4 V mặc định (VSET chỉnh nhẹ), sạc lại khi < 8,0 V | done.land (link trên) – TODO đối chiếu bảng điện của datasheet gốc |
| Cân bằng | **Có cho 2S** (chân VBATM/VBAT_GND), dòng **20–40 mA**; **không có cho 3S** | datasheet V1.11 pin 23/24; dòng: done.land |
| NTC | có; 20 µA; mặc định điện trở 51 kΩ (không NTC); NTC 100 kΩ B4100 cần đổi 82 kΩ | done.land |
| Bảo vệ khác | quá áp/thiếu áp vào (chỉnh được), quá dòng/ngắn mạch đầu ra, quá nhiệt IC (done.land: > 135 °C), hẹn giờ sạc (mặc định 24 h) | datasheet V1.11 mục 1; done.land |
| Mâu thuẫn | EEWorld ghi 2S tối đa **12 W**, 3S 15 W; listing module ghi 15 W hoặc 18 W | https://en.eeworld.com.cn/Reference_Designs/detail/93829 – **TODO đo dòng sạc thật** |
| Bảo vệ quá xả khi dùng tải | **Không dựa vào IP2326** – đây là IC sạc; quá xả/quá dòng tải do BMS (5.3). (done.land có ghi "over-discharge" ở Overview nhưng không mô tả; coi như chưa xác nhận) | – |
| Kích thước module | **TODO đo hàng mua**. Listing tham khảo: ~25 × 18 × 6 mm (robu.in, bản 1 A/2 A), 31 × 18 mm (bản khác) | https://robu.in/product/2s-8-4v-2a-18650-lithium-battery-charger-module-type-c ; khác nhau theo nhà bán |
| Cảnh báo lắp | dây vào/ra AWG 18–22; sụt áp đầu vào làm IC từ chối sạc; dây pin dài làm đọc sai áp pin | done.land |

### 5.3 BMS 2S có cân bằng
Module "BMS 2S 8,4 V có cân bằng" bán phổ biến thường dùng **HY2120** (bảo vệ 2 cell) + MOSFET đôi 8205A, phần cân bằng dùng IC kiểu **HY2213** mỗi cell (TODO: soi chữ trên chip module mua về – hậu tố quyết định ngưỡng).

**HY2120 (HYCON, DS-HY2120-V15)** – nguồn: https://static.chipdip.ru/lib/671/DOC012671868.pdf
| Biến thể | Quá sạc VCU | Nhả VCL | Quá xả VDL | Nhả | Quá dòng xả VDIP | Quá dòng sạc |
|---|---|---|---|---|---|---|
| HY2120-AB | 4,35 ±0,025 V | 4,15 | 2,30 ±0,08 V | 3,00 | 300 ±30 mV | −210 mV |
| HY2120-CB | 4,28 ±0,025 V | 4,08 | 2,90 ±0,08 V | 3,00 | 200 ±30 mV | −210 mV |
| HY2120-FB | 4,30 | 4,10 | 2,90 | 3,00 | 200 mV | −210 mV |
| HY2120-LB | 4,25 | 4,05 | 2,80 | 3,00 | 200 mV | −210 mV |
| HY2120-OB | 4,25 | 4,05 | 2,80 | 3,00 | 100 ±15 mV | −100 mV |
(Bảng đầy đủ AB…OB trong datasheet. Ngưỡng là **mỗi cell**.) **HY2120 không có cân bằng** – cần IC cân bằng riêng.

- **Dòng xả liên tục/đỉnh của module**: không phải số của IC. Dòng cắt ≈ VDIP / R_on tổng của MOSFET trên đường xả. Ví dụ FS8205A: R_DS(on) tối đa 25 mΩ @ V_GS 4,5 V, I_D 6 A @ 25 °C (Fortune Semicon) → module dùng 1 cặp 8205 với VDIP 200 mV cắt ở cỡ vài A; nhãn "10 A/20 A" là nhờ ghép song song nhiều MOSFET. Nguồn FS8205A: https://www.lcsc.com/datasheet/lcsc_datasheet_Fortune-Semicon-FS8205A_C16052.pdf (số trích qua tìm kiếm, TODO mở datasheet đối chiếu). **TODO: chọn module ghi rõ dòng liên tục ≥ 2× dòng tải đo được, đo thật dòng cắt.**
- **HY2213 (cân bằng 1 cell, HYCON DS-HY2213-V05)**: ngưỡng phát hiện 4,000–4,500 V ±25 mV tùy biến thể (LCSC https://www.lcsc.com/product-detail/C113632.html). **TODO**: ngưỡng của BB3A và dòng cân bằng (đặt bằng điện trở ngoài) – chưa mở được datasheet gốc.
- Kích thước module: **TODO đo hàng mua**. Listing tham khảo bản 2S 20 A có cân bằng: 48 × 20 × 3,4 mm (AliExpress wiki HW-391, nguồn yếu): https://www.aliexpress.com/s/wiki-ssr/article/hw-391

So sánh ngưỡng 1 cell (để hiểu): DW01A (1S) quá sạc 4,30 V (4,25–4,35), quá xả 2,40 V (2,30–2,50), quá dòng 150 mV (120–180), ngắn mạch 1,2 V – nguồn: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/7158/5272_DW01.pdf

**Khuyến nghị chọn BMS**: biến thể quá xả cao (**CB/FB, 2,9 V/cell → cắt ở 5,8 V**) tốt cho tuổi thọ cell và cho bộ não 5 V; AB (2,3 V) xả sâu hơn, hại cell. Quá sạc ≤ 4,30 V/cell.

### 5.4 Cầu chì + công tắc
- **Cầu chì**: đặt ngay sau P+ của BMS; dòng định mức **> dòng tải liên tục** và **< dòng cắt BMS** và **< dòng xả liên tục của cell**. Ba số này đều **TODO** (dòng kẹt motor/servo CyberBrick chưa đo – form-spec 3.3; dòng cắt BMS theo module; cell theo datasheet hãng). Loại: cầu chì ống nhỏ/ô tô mini (thay được, cô giữ) hơn là PTC (PTC có thể dùng cho từng cổng jack, đã có ở form-spec 3.3).
- **Công tắc**: CyberBrick đã có công tắc XA007 (XH2.54) – TODO dòng định mức XA007. Nếu tự mua: công tắc gạt/rocker định mức ≥ cầu chì, đặt ở chỗ cô bật được, bé khó gạt nhầm.

### 5.5 Nguồn cho bộ não
| Tải | Yêu cầu | Từ 2S (5,8–8,4 V sau BMS CB) | Nguồn |
|---|---|---|---|
| Arduino UNO R3 qua VIN/jack DC | **7–12 V** khuyến nghị; VIN tối đa tuyệt đối 20 V, không khuyên dùng gần mức đó; ổn áp NCP1117ST50 | **Không đủ** khi pin < 7 V (giữa–cuối chu kỳ xả 2S) → UNO reset/sụt áp | A000066 datasheet mục 2.2: https://docs.arduino.cc/resources/datasheets/A000066-datasheet.pdf ; ổn áp: Eagle `UNO-TH_Rev3e.brd` (U1) |
| Bo ESP32 dạng UNO (Wemos D1 R32) | listing ghi VIN 7–12 V, ổn áp AMS1117-3.3; có bo ra 3,3 V thấp (< 3 V) | không đủ ở cuối xả như UNO | https://www.cnx-software.com/2017/09/04/espduino-32-wemos-d1-r32-esp32-boards-support-some-arduino-uno-shields/ ; TODO đo bo của trường |
| ESP32 / XA003 | 5 V vào ổn áp 3,3 V của bo | qua buck 5 V | – |

- **Khuyến nghị**: buck **Pololu D24V22F5** (5 V, 2,5 A điển hình ở 24 V vào, VIN 5,3–36 V tùy sụt áp, có chống ngược cực, 17,8 × 17,8 × 8 mm): https://www.pololu.com/product/2858 → cấp **5 V** cho bộ não (UNO: qua chân 5V hoặc cổng USB – TODO: đối chiếu cảnh báo của Arduino khi cấp chân 5V, vì bỏ qua ổn áp/bảo vệ của bo; VUSB tối đa 5,5 V theo datasheet A000066).
- Phương án thay thế đã dùng trong dự án: **Pololu S9V11F5** buck-boost 5 V (VIN 2–16 V, cần 3 V để khởi động, 1,5 A khi VIN ≥ 5 V, 7,6 × 11,4 × 3,8 mm, **không chống ngược cực**): https://www.pololu.com/product/2836 – giữ 5 V cả khi pin xuống thấp, nhưng dòng nhỏ hơn.
- Motor/servo CyberBrick lấy **7,4 V trực tiếp** sau cầu chì (bo thu XA004 cần ≥ 7,4 V danh định theo `tools/parts-library/components.yaml`, pin gốc PC003 cũng 2S).

### 5.6 Sạc an toàn ở trường mẫu giáo (quy trình đề xuất – đưa vào ASSEMBLY.md/hướng dẫn cô)
1. Cô tắt công tắc → mở nắp đáy (nếu cổng sạc giấu) → cắm củ sạc USB 5 V (IP2326 nhận 4,5–9,5 V; không dùng nguồn lạ).
2. Sạc trên khay chống cháy, có người lớn trong phòng, **không qua đêm**; IP2326 có hẹn giờ 24 h nhưng không thay người trông.
3. Sờ vỏ khi sạc: nóng bất thường → rút. Gắn NTC lên cell nếu module có chân NTC (TODO module có NTC không).
4. Đèn báo đầy → rút, đóng nắp. Không để bé cầm khối pin khi đang sạc.
5. Định kỳ (TODO tần suất) kiểm cell phồng/dây sờn; cất pin ~50 % khi nghỉ hè (thực hành chung, TODO nguồn).

### 5.7 Kết luận
**Khuyến nghị: 2S 18650 + BMS 2S có cân bằng (HY2120-CB/FB hoặc tương đương, ghi rõ dòng) + module sạc USB-C IP2326 sạc qua P+/P− + cầu chì + công tắc + buck 5 V D24V22F5 cho bộ não.**
Đánh đổi: (+) 7,4 V dùng thẳng cho motor/servo CyberBrick, sạc bằng củ USB thường, cân bằng 2 lớp (IP2326 + BMS); (−) 4 module + dây → hộp pin to hơn (TODO kích thước sau khi đo module), không cấp UNO qua VIN được ở cuối chu kỳ xả nên bắt buộc buck 5 V, nhiều mối hàn → cần kiểm chập trước khi lắp cell.
**Phương án 1S (TP4056 + DW01A/FS8205 + boost 5 V): đã loại** – không có 7,4 V cho motor/servo CyberBrick.

---

## 1. Gạch tương thích LEGO System cho in FDM

### 1.1 Số danh nghĩa và số các nguồn
| Thông số | LEGO.scad (cfinke) | Cailliau (thiết kế) | Ghi chú |
|---|---|---|---|
| Bước (pitch) | 8 | 8,0 | khớp |
| Cao gạch / tấm | 9,6 / (tấm 3,2 = 1/3) | 9,6 / 3,2 | khớp |
| Núm (stud) Ø × cao | **4,8 × 1,8** | **4,9 × 1,8** | lệch 0,1 – lý do có bàn thử |
| Khe giữa gạch (mỗi bên) | `wall_play = 0.1` | 0,1 / bên (2×4 = 31,8 × 15,8) | khớp |
| Khe núm–ống/vách | `stud_play = 0.03` | – | |
| Vách ngoài | 1,2 (có gân trong 0,7 dày) | không ghi | |
| Ống đáy (tube) ngoài | **6,454** (tính: 4,8 + 2 × 0,827) | **6,4137** (tính) | công thức cfinke: tâm ống–tâm núm = √2 × (8 − 0,1 − 3,9) = 5,657 → vách ống = 5,657 − 2,4 − 0,03 − 2,4 = 0,827 |
| Ống đáy trong | **4,8** (= núm) | 4,9 (đo) | |
| Nóc (roof) | 1,0 | – | |
| Núm rỗng trong | 3,18 + 0,02 | 3,1 | |
| Lỗ Technic ngang | Ø4,8, tâm cao 5,8, bậc Ø6,2 sâu 0,9 | Ø4,9, bậc Ø6,2 sâu 0,8 | |
| Trục chữ thập | Ø5, gân rộng 2,0 | Ø4,8 | |

Nguồn:
- cfinke/LEGO.scad (398 sao, MIT, cập nhật 2026-07-18): https://github.com/cfinke/LEGO.scad – file https://raw.githubusercontent.com/cfinke/LEGO.scad/master/LEGO.scad
- Robert Cailliau, LEGO Dimensions – General Considerations: https://www.cailliau.org/en/Alphabetical/L/Lego/Dimensions/General%20Considerations/

### 1.2 Bù cho FDM (nguồn đã in)
- LEGO.scad – preset người dùng in thật (hệ số `stud_rescale` nhân đường kính núm): Ender 3 Pro PLA **1,03** (→ Ø4,94), Orion Delta T-Glase **1,0475** (→ 5,03), Orion Delta ABS **1,022** (→ 4,91). **Bambu A1 Mini PETG: `wall_splines_rescale = 0.3`** (gân trong vách còn 30 % → bớt chặt), không đổi núm. → Với máy Bambu + PETG, nguồn duy nhất cho thấy **chặt ở gân vách**, không phải ở núm.
- Air & Wodehouse 2024 (DESIGN 2024, Cambridge, https://doi.org/10.1017/pds.2024.173): in gạch 2×4 để ghép với LEGO thật; vách 1,10 in ra rỗng với đầu 0,4 → đổi **vách 0,8 (bội 0,4)** thì ghép được; lực tách 2 gạch 2×4 LEGO ~**2,5–3 N**; in núm hướng lên, không support. Máy MakerBot/Stratasys, ABS (không phải PETG).
- Meshy blog (nhà bán công cụ, nguồn yếu): núm FDM 4,75–4,85, lỗ anti-stud 4,90–5,00, Bambu bù XY −0,10 đến −0,15: https://www.meshy.ai/blog/lego-compatible-3d-print-tolerances – **chỉ tham khảo**.
- Chưa tìm được mẫu cộng đồng có ghi rõ **Bambu A1 + PETG** với số núm đã chốt → **TODO**: tải 1 mẫu gạch đã in chạy thật (MakerWorld) → `measure_features` → fit-library.

### 1.2b Kết quả bàn thử (Tuan 2026-12-03, Bambu A1 + PETG Basic, bù XY 0)
- Núm in **Ø4,95** cắm vào LEGO thật: đạt (4,75–4,90 không). Ống đáy **Ø6,45**, vách 1,2, gân đủ: đạt (6,35/6,55, gân 30 %, vách 0,8 không).
- Khác preset A1 Mini PETG của LEGO.scad (gân 30 %): với A1 + PETG Basic ở STLab, **gân đủ** mới đạt.

### 1.3 Đề xuất bàn thử độ ép (1 bàn, gộp – theo `mau-thu-nho-gon`)
- **Núm**: **Ø4,75 / 4,80 / 4,85 / 4,90 / 4,95** (cao 1,8) – phủ dải từ Meshy (4,75–4,85), số danh nghĩa cfinke 4,8, Cailliau 4,9 và preset ≈ 4,91–4,94 của cfinke.
- Giữ cố định phía nhận: ống đáy ngoài 6,45 / trong 4,8, vách 1,2 (thêm 1 biến thể vách 0,8 theo Air & Wodehouse), khe 0,1/bên, nóc 1,0.
- Mỗi núm ghép thử: (a) gạch STLab–STLab, (b) 1–2 viên LEGO thật (form-spec 9.3). Chấm: lọt/không, giữ được khi lật ngược, tách bằng tay bé được không.
- Bambu Studio: bù XY lỗ/viền = 0 cho bàn thử (để số STL là số thật), ghi lại profile.

---

## 2. Technic – đối chiếu fit-library
| Mục | fit-library `ddw-kart/technic-pin-printed` (in thật, A1 mini, PLA) | Danh nghĩa (cfinke / Cailliau) |
|---|---|---|
| Lỗ xuyên | **Ø4,92** | 4,8 / 4,9 |
| Chốt | **Ø4,6** (khe 0,32), dài 15,7, ngạnh Ø5,84 + khe xẻ 2,4–3,0 | nominal 4,8 |
| Bậc lõm 2 mặt | **Ø6,1 sâu ~0,9** (biến thể 0,7) | Ø6,2 sâu 0,9 / 0,8 |
| Bước, dày khung | 8 / 8 | 8; tâm lỗ cách đáy gạch 5,8 (cfinke) |
| Trục chữ thập | **fit-library chưa có** | Ø5 gân 2,0 (cfinke) / Ø4,8 (Cailliau) → **TODO** mẫu đã in |

Nguồn fit-library: `tools/model-study/fit-library/fits.json` (mục ddw-kart/*), ghi chú `docs/research-notes/ddwmaker-mecanum-kart-fits.md`. Lỗ in thật 4,92 khớp gần số Cailliau 4,9 → dùng **số fit-library** (đã chạy thật) làm điểm xuất phát; PETG phải in thử (form-spec 1.1).

---

## 3. Arduino UNO R3 – footprint chính hãng
Nguồn chính: file Eagle chính thức `UNO-TH_Rev3e.brd` trong **A000066-cad-files.zip** (https://docs.arduino.cc/static/6bb7a3ca51ebee82a252f60c0b418787/A000066-cad-files.zip, link từ https://docs.arduino.cc/hardware/uno-rev3/), đối chiếu hình "Board Outline & Mounting Holes" trong datasheet A000066 (https://docs.arduino.cc/resources/datasheets/A000066-datasheet.pdf).
Gốc tọa độ: **góc dưới-trái, nhìn từ mặt linh kiện**, x theo chiều dài, cạnh x = 0 là cạnh có USB-B + jack DC.

| Mục | Giá trị (mm) |
|---|---|
| Bo (outline lớp 20) | **68,58 × 53,34** (2700 × 2100 mil); góc phải có vát |
| Lỗ bắt vít | **4 × Ø3,20** (126 mil) |
| Lỗ 1 (dưới-trái, cạnh jack DC) | (13,97 ; 2,54) |
| Lỗ 2 (trên-trái, cạnh USB) | (15,24 ; 50,80) |
| Lỗ 3 (dưới-phải) | (66,04 ; 7,62) |
| Lỗ 4 (trên-phải) | (66,04 ; 35,56) |
| USB-B (X2, PN61729) | thân (silkscreen) y = 32,20 → 44,00 (rộng 11,8, tâm y = 38,10); x = −6,34 → 9,41 (**lòi ra 6,34 ngoài cạnh bo**) |
| Jack DC 2,1 mm (X1) | thân (silkscreen) y = 3,30 → 12,29 (rộng ~9,0); x = −1,80 → 11,68 (lòi ra ~1,8) |
| Chiều cao USB-B, jack DC trên mặt bo | **TODO** (Eagle không có; đo bo thật hoặc STEP) |
| Tâm lỗ jack DC theo chiều cao | **TODO** đo |

Khoét vỏ: lấy thân + 0,2 mm (quy tắc `maker/CLAUDE.md`) làm điểm xuất phát, TODO in thử. Datasheet hình vẽ chỉ ghi 4 kích thước kiểm tra: 600 mil (15,24), 100 mil (2,54), 700 mil (17,78 từ mép trên), 1800 mil (45,72 từ mép trên), 2600 mil (66,04), 2000 mil (50,80) – **khớp** file Eagle.

**Bo ESP32 dạng UNO (Wemos D1 R32 / "ESP32 UNO")**: **không có bản vẽ chính hãng**; CNX ghi 66 × 53,3 mm, Cirkit Designer ghi 68,6 × 53,4 mm (mâu thuẫn); không nguồn nào xác nhận 4 lỗ trùng UNO. Cổng USB của nhiều bản là micro-USB (khác USB-B) → **TODO đo bo thật của trường** trước khi vẽ tấm bắt bo; nên làm tấm bắt có rãnh dài cho lỗ.
- https://www.cnx-software.com/2017/09/04/espduino-32-wemos-d1-r32-esp32-boards-support-some-arduino-uno-shields/
- https://docs.cirkitdesigner.com/component/ed1cbaed-50a5-4855-a5a6-ec79219f204b/wemos-esp32-d1-r32

---

## 4. Jack RJ12 6P6C hàn mạch

> **2026-12-04 Tuan đổi sang RJ45 8P8C** (form-spec 3.0). Bảng RJ12 dưới giữ tham khảo. **TODO RJ45:** đo jack hàn mạch cắm ngang không biến áp mua về
> (rộng × cao × sâu, lỗ chân, lẫy trên/dưới) + tra datasheet đúng mã nếu có.

### 4b. RJ45 8P8C cắm ngang, không bọc kim, không LED – số cộng đồng (tra 2026-12-04, **chưa đo hàng mua**)
Hàng Tuan mua: Thế Giới Module "Cổng RJ45 8P8C không đèn LED cong 90 độ" (không datasheet). Kiểu thân này là footprint chung của
Amphenol 54602-908LF / Molex 95501-2881 → dùng số dưới làm **nháp CAD tham số**, đo hàng thật rồi thay.
| Mục | Giá trị | Nguồn |
|---|---|---|
| Mặt bằng thân (rộng × sâu) | 15,30 × 17,74 (đường F.Fab) | KiCad `RJ45_Amphenol_54602-x08_Horizontal.kicad_mod` (gitlab kicad-footprints) |
| Mặt bằng thân Molex 95501-2881 | 15,24 × 18,1 | RS 2400935 |
| Thân dài hàng VN | 18 (loại ngắn 58-8P8C) / 21 (loại dài 59-8P8C) | banlinhkien.com |
| Chiều cao thân trên PCB | **TODO** – 13,4 (AICO E59QWY119621, rộng 15,15); bản vẽ Amphenol c-bmj-0102 / Molex SD bị chặn tải | aico-electronics.com |
| Chân tín hiệu | 8 chân, 2 hàng so le: bước 2,54 trong hàng, 2 hàng cách 2,54, lệch 1,27; lỗ khoan Ø0,76, pad Ø1,5 | KiCad (như trên) |
| Chốt nhựa định vị | 2 lỗ PCB Ø3,2, tâm cách nhau 11,43, cách hàng chân 1 khoảng 6,35 về phía sau | KiCad; Arrow 95501-2881 ("11.43") |
| Lẫy | phía PCB hay phía trên: **TODO** nhìn hàng thật | – |
- Lòng khối đèn 2 tầng: sàn ~4,2 + PCB 1,6 + thân ~13,4 ≈ 19,2 → **sát nóc**, phải đo chiều cao thật trước khi chốt 2 tầng.
"95001" trong tên bán hàng là **số quy cách đóng gói Molex PK-95001-001**, dòng jack thật là **Molex 95501**.

| Mục | Molex 0955012661 (không bọc kim) | Same Sky CRJ051-1-TH (bọc kim, có lẫy lò xo) |
|---|---|---|
| Kiểu | góc phải (cắm ngang), xuyên lỗ, 6/6, low profile | góc phải, xuyên lỗ, 6P6C |
| Kích thước ngoài | cao **11,50** (jack height); dài × rộng **TODO** bản vẽ SD-95501-001 (RS ghi 13,21 × 11,5 × 18,1 – chưa rõ trục) | **rộng 13,56 × cao 11,75 × sâu 18,65** |
| Dòng/áp | 1,5 A/tiếp điểm; 125 V DC | 1,5 A; 150 V AC |
| Bước chân | mating 1,02; chân hàn 1,27 (2 hàng) | chân 1,27 × 5 = 6,35, 2 hàng cách 2,54 |
| Lỗ PCB | TODO bản vẽ | 6 × Ø0,89; 2 chốt định vị Ø3,25 cách 10,16; 2 chân bọc kim Ø1,60 cách 13,57 |
| PCB khuyến nghị | 1,57 | 1,6 |
| Lẫy (latch) | "Inverted/Top latch: No" → lẫy ở phía PCB (tab down) – TODO xác nhận trên bản vẽ | hình mặt trước: tiếp điểm ở trên, rãnh lẫy ở dưới (phía PCB) – TODO xác nhận hàng thật |
| Khoét panel | **không có trong tài liệu** | **không có trong tài liệu** |
| Nguồn | https://www.farnell.com/datasheets/3600139.pdf (0955012611, cùng dòng) ; https://static.chipdip.ru/lib/771/DOC031771233.pdf (0955012661) | https://www.sameskydevices.com/product/resource/crj051-1-th.pdf (rev 1.02, 2024-09-12) |

- Cửa sổ vỏ in: điểm xuất phát = thân jack + 0,2 mm (quy tắc dự án), ví dụ CRJ051: **13,76 × 11,95** – **TODO in thử với jack thật**; miệng phích chuẩn 6P cần thông, không che lẫy.
- **Module breakout RJ12 bán sẵn**: **TODO** – không tìm được datasheet hãng; kích thước/lỗ bắt khác nhau theo nhà bán → đo module mua về rồi mới vẽ (form-spec 9.2 dùng cho giai đoạn thử).
- Jack bán ở VN thường là hàng tương đương không tên → **TODO đối chiếu kích thước hàng mua với bảng trên**.

---

## TODO tổng hợp
1. Dòng tải thật (motor/servo kẹt) → chọn cầu chì, BMS, cell (5.3, 5.4).
2. Soi hậu tố chip BMS mua về (HY2120-xx, HY2213-xx); ngưỡng + dòng cân bằng HY2213 từ datasheet gốc.
3. Đo kích thước module IP2326, BMS, công tắc → vẽ hộp pin; kiểm module IP2326 có pass-through không, có NTC không.
4. Cảnh báo Arduino khi cấp 5 V qua chân 5V (5.5).
5. Mẫu gạch LEGO cộng đồng in thật (Bambu/PETG) → `measure_features`; bàn thử 5 cỡ núm (1.3); trục chữ thập.
6. Chiều cao USB-B / jack DC UNO; đo bo ESP32 dạng UNO của trường.
7. Bản vẽ Molex SD-95501-001 (khoét panel, vị trí lẫy); module breakout RJ12.
