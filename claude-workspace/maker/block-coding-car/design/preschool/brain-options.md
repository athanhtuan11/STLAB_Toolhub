# Bộ não khối gạch STLab – đề xuất phương án (CHỈ ĐỀ XUẤT, chưa dựng CAD)

> **Tuan chốt 2026-12-04: ESP32 → phương án B (bo ESP32 dạng UNO).** Arduino UNO R3 (AVR) không có Wi-Fi → không dùng được với app máy tính bảng. Chờ: mẫu bo của trường (đo lỗ, cổng USB), driver motor có sẵn.

Phiên tự chạy 2026-12-04 soạn theo `docs/plans/auto-run-20261204-brick-blocks.md` việc 3. Chờ Tuan chọn rồi mới dựng CAD.
Số linh kiện lấy từ `tools/parts-library/components.yaml`; chưa có nguồn → `TODO`. Đơn vị mm.

## 0. An toàn (đọc trước)
- Pin CyberBrick **PC003 là Li-ion 2S 7,4 V** (14500, 800 mAh theo tên CAD / 700 mAh theo Accessories Specification – đọc nhãn thật).
  `TODO`: pin có mạch bảo vệ không, dòng xả tối đa (A) – chưa có số.
- Bé 5–6 tuổi **không cắm/sạc pin**: cô sạc bằng sạc 7,4 V của bộ, có người trông; pin nằm trong khối **bắt vít**, bé không mở được;
  pin phồng/móp/nóng bất thường → bỏ. Không ghép song song PC003 với pin khác mức sạc (`hardware/power-board-spec.md`).
- Không cấp 7,4 V thẳng vào chân 5 V của bo ESP32/UNO → luôn qua mạch hạ áp 5 V.
- Cổng RJ45 mang nguồn → cắm nhầm cáp mạng LAN/PoE vào là rủi ro (form-spec mục 3.0): dán nhãn "chỉ cáp STLab", chân motor
  chỉ có điện sau khi bộ não đọc đúng ID khối.
- Nhiệt: XA004 tối đa 3 A tổng; motor 030 dòng khởi động ≤ 350 mA/con (LA024) → 2 motor kẹt cùng lúc vẫn dưới 3 A, nhưng khối kín:
  `TODO` đo nhiệt độ (°C) XA004 trong khối sau 10 phút chạy xe.

## 1. Linh kiện có sẵn (bộ ZK003 – Tuan có 3 bộ)
| Linh kiện | Hộp bao | Ghi chú |
|---|---|---|
| Lõi XA003 (ESP32-C3, MicroPython) | 23,2 × 27,9 × 11,5 | pin 3,7–12,6 V hoặc USB-C 5 V |
| Lõi + shield thu XA004 | 29,0 × 22,6 × 30,0 | vào 7,4–12,6 V (XH2.54), **3 A**; 2 motor DC (SH1.0 2P), 4 servo 5 V, 2 WS2812 (SH1.0 3P). `TODO` dòng mỗi cổng motor |
| Công tắc XA007 | 20,5 × 19,8 × 32,0 | 3 A, ≤ 12,6 V, XH2.54 |
| Pin PC003 | 28,4 × 158,9 × 18,5 (gồm dây) | `TODO` đo thân pin |
| Mạch RJ45 ra chân bản ngang | 34 × 28 × 1,6 | đã dùng cho khối đèn/servo/motor (`brick-system.json`) |
Giới hạn: 3 bộ = **6 shield thu XA004** → tối đa 6 bộ não loại A.

## 2. Phương án

### A. XA003 + XA004 (khuyến nghị cho bản 1)
- Có sẵn driver motor + cổng servo + LED, không cần mạch công suất thêm; firmware MicroPython (`TODO` kiểm khả thi nhận lệnh app qua
  Wi-Fi – repo CyberBrick_Controller_Core, đã ghi README).
- Nối XA004 → RJ45: dây SH1.0/header hàn vào lỗ 2,54 của mạch RJ45 (hàn trước khi lắp, như khối đèn).
- **Số cổng: 2 cổng RJ45 (đề xuất bản 1)** – đủ 3 mô hình: xe (2 khối motor), cún (servo + đèn), quạt (motor + đèn). XA004 chỉ có
  2 kênh motor nên cổng thứ 3–4 chỉ dùng cho servo/đèn.
- Bố cục 2 cổng: mạch RJ45 mặt trước + mạch RJ45 mặt sau (cùng tầng, quay 180°), XA004 đứng giữa phía trên 2 mạch (giữa 2 jack còn
  ~24 mm ≥ 22,6). Ước cỡ khối **6×8 núm, ~14 tấm (≈ 44,8 cao)** – `TODO` dựng thử, kiểm cáp SH uốn được.
- Pin: **khối pin riêng** (PC003 + XA007 trong khối bắt vít, hoặc board pin tự đóng `hardware/power-board-spec.md`) nối bộ não bằng
  giắc XH2.54 – bộ não nhỏ hơn, cô thay/sạc pin không mở bộ não. XA004 dùng thẳng 7,4 V (không cần buck 5 V).
- Đánh đổi: tối đa 6 bộ não; phụ thuộc firmware CyberBrick; 2 cổng (4 cổng → xem mục 3).

### B. Bo ESP32 dạng UNO (phương án nhân rộng)
- Bo UNO R3 footprint 68,6 × 53,3 (Arduino UNO R4 WiFi trong components.yaml: hộp bao 70,5 × 53,3 × 14,5) → khối **10×8 núm**,
  4 cổng RJ45 xếp được (2 trước + 2 sau, mỗi mạch 34 rộng → 2 mạch cạnh nhau cần ~70 trong vách 75,8).
- Cần thêm: **driver motor** (L298N trong thư viện quá to 43 × 43 × 28; nên dùng loại nhỏ – `TODO` chọn từ đồ sẵn có, không đề nghị mua),
  **buck 5 V** (Pololu S9V11F5 như xe, 1,5 A; servo nhiều thì D24V22F5 2,5 A), PTC + công tắc nguồn cổng (form-spec 3.2).
- Nối: header đực của UNO → dây Dupont → lỗ 2,54 mạch RJ45 (dây dài, nhiều mối hàn).
- Đánh đổi: không giới hạn số bộ não (trường có nhiều bo), nhưng khối to + nhiều dây + phải tự làm mạch nguồn/driver; cao ≥ 14 tấm
  (jack 21,2 + bo UNO + header + dây).

### C. 1 bo tự làm mang 4 jack (dài hạn)
- 1 PCB tự thiết kế: 4 jack RJ45 + PTC + MOSFET bật nguồn cổng + chia áp đọc ID, cắm XA003 hoặc ESP32 mini lên → khối não gọn
  (~6×6 × 12 tấm như form-spec 48 × 48 × 38,4).
- Đánh đổi: phải đặt làm PCB (Tuan tự quyết, Claude không đề nghị mua); hàn chân jack bước 1,02 khó – lý do Tuan đã chuyển sang mạch
  RJ45 bán sẵn.

## 3. 4 cổng bằng 4 mạch RJ45 34 × 28?
- Mỗi mạch chiếm gần nửa khối 6×6; 4 mạch cùng tầng không đủ chỗ ở 6×6 hay 8×8 (2 mạch đối diện + 2 mạch hai bên chồng nhau ở góc).
- Được nếu: 2 tầng mạch (trước/sau tầng dưới, trái/phải tầng trên) → khối 8×8 × ~16 tấm (≈ 51 cao); hoặc khối 10×8 với 2 mạch cạnh nhau
  mỗi mặt (phương án B).
- Kết luận: 4 cổng chỉ hợp lý với phương án B (khối to sẵn) hoặc C (bo tự làm). Phương án A: **2 cổng**.

## 4. Khuyến nghị
**A – XA003 + XA004, 2 cổng RJ45 (trước + sau), khối 6×8 × ~14 tấm màu vàng, pin PC003 + XA007 ở khối pin riêng bắt vít.**
Lý do: dùng đồ có sẵn, ít hàn nhất, không cần mạch công suất; đủ 3 mô hình mẫu giáo. B làm sau khi cần > 6 bộ não.

## 5. Câu hỏi chờ Tuan (đã chép vào README)
1. Chọn A / B / C? Bản 1 chỉ 2 cổng RJ45 có được không (đủ xe, cún, quạt)?
2. Pin: khối pin riêng (PC003 + XA007) hay board pin tự đóng 2S2P (`power-board-spec.md`, đang chờ duyệt)?
3. Phân chân RJ45 cho motor: 2 dây motor đi 2 chân đơn hay ghép đôi chân (dòng tiếp điểm RJ45 – `TODO` datasheet jack thật)?
