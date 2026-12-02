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

## Bước tiếp
1. Khi Tuan mua module (sạc IP2326, BMS 2S, S9V11F5, đế cầu chì, công tắc, giắc XH2.54) → đo kích thước thật → vẽ board mang module (PCB 2 lớp hoặc bo đục lỗ v0) + khối pin in 3D.
2. Đo dòng motor/servo CyberBrick → chốt cầu chì.
