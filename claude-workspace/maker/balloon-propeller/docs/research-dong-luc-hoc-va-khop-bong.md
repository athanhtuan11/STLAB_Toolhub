# Nghiên cứu: vì sao v0.1 không quay + khớp gắn bóng không tuột (2026-12-16)

Báo cáo tham khảo (deep-research, 98 agent, kiểm chéo 3 phiếu/claim). **Chưa sửa model** – chờ Tuan chọn hướng.

## 1. Vì sao gắn bóng mà cánh không quay

### Đối chiếu với số thật trong `solidcraft/propeller-params.json`
| Đường khí | Tiết diện (mm²) | Ghi chú |
|---|---|---|
| Lỗ ống cổ Ø5 | 19,6 | |
| 3 lỗ ngang Ø2,5 (chỗ thắt) | 14,7 | khí vào **khe vành quanh ống** trước, rồi mới vào buồng |
| **Rò trên**: khe côn nắp Ø16, khe pháp tuyến 0,5 | ≈ 26 | hở thẳng ra mặt trên (lỗ côn mở tại z = 0 khi in) |
| **Rò dưới**: khe ống Ø8 ↔ lỗ Ø9 | 13,4 | thông xuống khe đứng 1,0 ở cổ chặn → ra ngoài |
| 3 ống cánh 4,8 × 2,4 (dài ~70 mm) | 34,6 | đường dài → cản nhớt lớn hơn khe ngắn |
| Miệng phun mỗi cánh: mở thành sau | 21,6 | 9 × 2,4 – hướng tạo mô-men |
| Miệng phun mỗi cánh: mở mặt dưới | ≈ 28 | 9 × 3,1 – phun **thẳng xuống**, không tạo mô-men |

**Kết luận (suy luận từ hình học, chưa đo):**
1. **Rò khí qua khe ổ in liền là nguyên nhân chính.** Tổng khe rò ≈ 39 mm², ngắn, nằm ngay sau lỗ ngang; ống cánh 34,6 mm² nhưng dài. Phần lớn khí ra khe ổ, không tới đầu cánh.
2. **Miệng phun hướng xuống nhiều hơn hướng ra sau.** Lỗ mặt dưới (~28 mm²) lớn hơn lỗ thành sau (21,6 mm²) → lực tiếp tuyến chỉ còn phần nhỏ; mô-men ∝ cos(góc lệch tiếp tuyến).
3. **Tiết diện không giảm dần về vòi.** Đúng phải là: ống bóng > lỗ cấp > ống cánh > vòi (vòi là chỗ hẹp nhất, nơi tăng tốc). v0.1 ngược lại: lỗ cấp 14,7 hẹp nhất, vòi mở rộng ~150 mm² → khí ra vòi chậm.
4. Ma sát ổ ít khả năng là nguyên nhân chính (ước ~0,2 mN·m so với trần ~3,4 mN·m), trừ khi khớp in liền còn dính.

### Cái đã chạy thật làm thế nào
- Đồ chơi thương mại + patent US3662487 (1972), US5312286 (1993): **không có khớp quay** – bóng gắn dưới moay-ơ, **quay cùng rotor** và bay lên. Hub rỗng → ống trong cánh → vòi đầu cánh phun **gần tiếp tuyến** (được chéo xuống; chéo ra ngoài tối đa ~45°).
- Áp bóng tham chiếu ~2 kPa → vận tốc phun lý thuyết ~60 m/s; vòi đơn trong patent Ø10 mm. Lực đẩy lý tưởng ≈ 2·Δp·A_vòi: vòi to → lực lớn hơn nhưng xả nhanh hơn.
- Ít nhất 3 cánh, chỉ cần ≥ 1 cánh có vòi. Đồ patent nặng ~6 g; rotor 10 g PETG nặng hơn → bay khó, nhưng không phải lý do không quay.

### Hai hướng sửa (Tuan chọn)
| Hướng | Làm gì | Được | Mất |
|---|---|---|---|
| **A (khuyến nghị)**: bỏ khớp quay | Rotor + ống cổ liền 1 khối, bóng quay theo | Không rò, đúng mẫu đã chạy, in đơn giản | Hết "in liền"; không quay tại chỗ, phải thả bay |
| B: giữ trục cố định, làm kín | Khe ổ nhỏ (≤ 0,3), ổ dài kiểu mê cung, bôi mỡ | Giữ dáng mẫu Cults3D | Khe nhỏ dễ dính khi in liền; vẫn rò, chưa chắc chạy |

Chung cho cả 2: vòi **chỉ mở thành sau** (bỏ lỗ mặt dưới hoặc chỉ chéo xuống ~15–30°, TODO thử), tiết diện vòi tổng **nhỏ hơn** lỗ cấp (ví dụ 3 vòi ~Ø2 → 9,4 mm²), lỗ cấp/buồng rộng ra.

**Thử nhanh không cần in lại:** dán băng keo/bôi mỡ kín khe côn trên + khe dưới, bịt lỗ mặt dưới miệng phun → xem có quay không.

## 2. Khớp gắn bóng không tuột
Các mẫu đã dùng **không dựa vào ma sát gờ nhỏ**, mà dùng 1 trong 3 cách:
- (a) **Rãnh vành khuyên** trên ống cắm ở đầu phía bóng – cổ bóng đàn hồi tự lọt vào (US3662487).
- (b) **Cổ chụp lớn ~Ø36** ôm chân bóng, mép ép vào thân bóng (US5312286).
- (c) Cắm ống vào cổ bóng rồi **siết dây thun / quấn băng keo** (NASA balloon car, pinwheel).

Đề xuất cho bản to gấp 2 (lõi Ø10 → Ø20, gờ Ø12 → Ø24): thay 2 gờ bằng **1 gờ kiểu ngạnh** (dốc phía đầu vào, vuông phía trong) + **1 rãnh đặt dây thun** phía sau gờ.
**Rủi ro:** không nguồn nào cho đường kính cổ bóng latex 9–12" và độ giãn tối đa (TODO đo). Lõi Ø20 có thể căng quá, khó lồng hoặc rách cổ → nên in mẫu thử vài cỡ (Ø14 / Ø17 / Ø20) trước.

## Nguồn
- US3662487 – https://patentimages.storage.googleapis.com/47/2c/fa/6df7e213a477e7/US3662487.pdf
- US5312286 – https://patents.google.com/patent/US5312286
- NASA pinwheel – https://www.grc.nasa.gov/WWW/K-12/TRC/Rockets/rocket_pinwheel.html
- NASA balloon car – https://www.grc.nasa.gov/www/K-12/BGP/Ashlie/BalloonRocketCar_easy.html
- JSME (tổn thất nhớt vòi hẹp) – https://jsme-fed.org/experiment-e/2021_4/002.html
- Balloon helicopter – https://en.wikipedia.org/wiki/Balloon_helicopter
- Mẫu Thingiverse 152804 (mirror) – https://harktech.co.uk/m/thingiverse/152804
