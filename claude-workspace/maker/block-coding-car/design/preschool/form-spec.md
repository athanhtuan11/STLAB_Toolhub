# Bước 0 – Bản mẫu giáo (5–6 tuổi): bộ chi tiết lắp ghép + app iPad

Tuan 2026-12-02: bé **5–6 tuổi (lớp lá)**, trường có **1 iPad (Safari)** → chơi theo **nhóm quanh 1 máy**; CyberBrick: trường có **3 bộ Ultimate (ZK003)**.
Ảnh duyệt: `contact-sheet.png` · `concepts/model-*.png` · `mockups/m1…m5-*.png`. Nguồn dựng ảnh: `make_models.py` (Blender) + `make_mockups.py` (PIL).
Không đổi CAD/code/firmware hiện có; mọi số cơ khí dưới đây là **đề xuất**, `TODO` = chưa đo/chưa có nguồn.

## 1. Ngôn ngữ hình khối
**Khối bánh kẹo to, bo tròn, mỗi khối một việc, màu theo chức năng, cắm là chắc** – 3 từ khóa: **mập – tròn – dễ cầm**.

### 1.1 Lưới và cỡ (giả định kiểu Duplo – TODO đo mẫu Duplo thật nếu trường có)
| Thông số | Đề xuất | Ghi chú |
|---|---|---|
| Bước stud P | **16 mm** | gần Duplo (TODO đo thật) |
| Chiều cao 1 tầng H | **19 mm** | TODO |
| Stud | Ø ≈ 9,4 × cao 4,6, bo đỉnh 1,1 | số ép chốt phải **in thử** (chưa có trong fit-library cho kiểu stud) |
| Thành vỏ | ≥ 2,0 mm (5 đường) | tay bé 5–6 tuổi bẻ mạnh, > mức tối thiểu 1,6 |
| Bo cạnh ngoài | 3 mm (vùng cầm), không bao giờ < 2 mm | học sinh nhỏ: không cạnh sắc |
| Mép đáy tiếp bàn in | vát 0,8 mm (không bo) | quy tắc in Textured PEI |
| Nóc khoang rỗng dưới khối | **vòm/vát 45°** (không cầu > 15 mm) | khoang 2×2 rộng 32 mm vượt cầu 15 mm → bắt buộc vòm; in stud hướng lên, không support |
Khối cấu trúc 2×2, 2×4, 3×3… (n × 16 mm); tấm đế 3×5, 4×6, 5×4, 7×4 (cao 1 tầng).

### 1.2 Chi tiết nhỏ – an toàn nuốt
- Chuẩn tham chiếu (đồ chơi trẻ **dưới 36 tháng**): ống thử vật nhỏ (small-parts cylinder) **Ø ≈ 31,7 mm (1,25 in), sâu ≈ 25,4–57 mm, cắt xiên** – ASTM F963 / 16 CFR 1501 và EN 71-1. **TODO đối chiếu bản chuẩn hiện hành** (số lấy từ trí nhớ, chưa đối chiếu văn bản). Bé 5–6 tuổi không bắt buộc, nhưng STLab **áp dụng làm mức an toàn** vì bàn chung với bé nhỏ hơn.
- **Quy tắc nội bộ (tự đặt, chưa phải chuẩn):** mọi chi tiết **gỡ được** có 3 cạnh bao a ≤ b ≤ c (tính cả stud): `√(a²+b²) ≥ 33 mm` **hoặc** `c ≥ 60 mm`. Hệ quả: nhỏ nhất **2×2 stud (32×32×19 + stud)**; **cấm 1×1, 1×2** (ảnh `concepts/model-gauge.png`: khối 2×2 trắng không lọt, khối 1×2 xanh lọt ống). Gate sau này: script kiểm hộp bao + in 1 ống thử Ø31,7×57 mm để thử thật.
- Không chốt rời, không vít lộ, không nam châm rời. Vít M2.5 (bộ kit có 100 vít M2.5×6) chỉ dùng **giấu bên trong khối điện tử**, bắt bằng tua vít, bé không tháo được.
- Dây: không dây lộ; dây nằm trong khối (xem 3). Dây ngoài khối nếu có: ≤ 150 mm, bọc ống, TODO đối chiếu giới hạn dây của EN 71-1.
- Nam châm: **không dùng ở v1** (bộ kit có 20 viên – để dành thầy cô). Nếu sau này dùng: chôn kín ≥ 1,2 mm nhựa mỗi mặt, in dừng lớp rồi chèn, nắp kín – quyết sau.

### 1.3 Kiểu khớp nối – 3 phương án
| | **A – Stud kiểu Duplo (STLab tự vẽ, P=16)** ★ | B – Stud riêng, P=16, không nhận tương thích | C – Technic P=8 + chốt (fit-library `ddw-kart/technic-pin-printed`) |
|---|---|---|---|
| Ý | Cắm từ trên, chân rỗng dưới, hình học gần Duplo | như A nhưng vẽ riêng, thêm gờ-rãnh chống xoay | thanh có lỗ Ø4,92 + chốt in |
| Hợp với | bé 5–6 tuổi: cắm một chiều, nghe "tách", trường có thể có Duplo sẵn | chống lỏng tốt hơn, không hứa lẫn lộn với Duplo | xe/khung cứng chắc cho lớp lớn |
| Đổi lại | cần thử in để chốt độ ép (PETG co ngót; fit-library chưa có số stud) – dùng lẫn Duplo thật **chưa chắc** | mất ưu thế dùng chung | chốt Ø4,6 là **vật nhỏ nuốt được** + cần dụng cụ nhổ chốt → **không hợp mẫu giáo** |
**Khuyến nghị A**, coi tương thích Duplo là phần thưởng chứ không cam kết. Bước tiếp: bàn thử 4 mẫu độ ép (khe 0,10/0,15/0,20/0,25 mm so với danh nghĩa; cộng quy tắc co ngót +0,2 mm của `maker/CLAUDE.md` làm điểm xuất phát). `TODO` kiểm tra gờ giữ để khối không bung khi bé lắc xe.

## 2. Khối điện tử – "bọc" lõi CyberBrick, không dây lộ
Linh kiện lấy từ bộ **Ultimate ZK003** (nội dung theo trang cửa hàng qua kết quả tìm kiếm, **TODO đối chiếu hộp thật**; số liệu kích thước từ `tools/parts-library/components.yaml`).

| Khối | Cỡ vỏ (đề xuất) | Chứa | Mặt ngoài |
|---|---|---|---|
| **Bộ não** (vàng) | 48 × 48 × 38 (3×3×2 tầng) | XA003 + shield thu XA004 (bbox 29,0 × 22,6 × 30,0), nút nguồn XA007 (bbox 20,5 × 19,8 × 32,0 – **TODO** có vừa không, có thể chỉ dùng công tắc trên đế) | 4 ổ cắm màu + dấu hình (xem dưới), nắp đáy bắt vít M2.5 giấu, lỗ thoát nhiệt nhỏ dạng khe (≥ 0,8 mm) mặt dưới |
| **Khối bánh** (xanh dương) | 64 × 32 × 19 (4×2×1) | motor LA024 có hộp số (bbox 12,0 × 52,2 × 15,5) | bánh Ø56 × 14 gắn cố định bằng vít giấu sau nắp bánh (không gỡ được) |
| **Khối servo** (xanh dương) | 32 × 32 × 38 (2×2×2) | servo PG001/PG002 (bbox 46,9 × 12 × 30,8 – **TODO**: servo nằm ngang cần vỏ 48 mm; phương án vỏ 3×2 thay 2×2) | **đĩa xoay Ø30** gắn trên trục (horn spline 40T, vít horn Ø2,3×4,5 giấu); thanh đuôi/cánh cắm vào đĩa bằng 2 stud |
| **Khối đèn** (tím) | 32 × 32 × 38 | hub LED XA006 / WS2812 (bộ có 2 hub + 6 LED) | chao nhựa trắng mờ mỏng 0,8 mm (TODO thử ánh sáng) |
| **Khối pin** (xám/trắng) | TODO | 2 pin Li-ion 14500 7,4 V 800 mAh của kit | **bé không mở/ không sạc**: nắp bắt vít M2.5 giấu, lỗ thoát nhiệt, dây pin trong khối; thầy cô sạc ngoài. Khuyến nghị đặt pin ngay trong khối bộ não nếu đủ chỗ (TODO đo) |

**Ổ cắm = màu + hình** (bé chưa đọc chữ, và để người mù màu phân biệt): ● bánh trái (xanh dương), ■ bánh phải (xanh dương), ▲ servo (xanh dương), ✦ đèn (tím). Cùng dấu hình xuất hiện **trên góc ô lệnh trong app** (`mockups/m3`, `m4`) → bé nối "ô ▲ trong app" với "ổ ▲ trên khối". Số cổng thật: shield XA004 có 2 DC (SH1.0), 4 servo (header 3 chân), 2 LED (SH1.0 3P) – **TODO** quyết cổng nào lộ ra ngoài.

**Cách cắm không lộ dây (phương án đề xuất):** mỗi khối ngoại vi (bánh/servo/đèn) có **dây ngắn đúc sẵn nằm trong rãnh có nắp** chạy dọc khối, kết thúc bằng **phích lớn 16 × 16 mm có then 1 chiều** cắm vào ổ cùng màu-hình trên bộ não; phích + ổ vỏ in, bên trong là đầu SH1.0/dây của kit. Đổi lại: phải chế phích (chưa có trong parts-library) → **TODO thử**; phương án thay thế v1 rẻ hơn: thầy cô **nối sẵn dây vào bộ não, bé chỉ ghép khối cấu trúc + chọn thiết bị trên iPad** (không cắm điện) – an toàn nhất, mất phần "bé tự nối điện". **Cần Tuan chọn.**

### Phương án rẻ: bo ESP32 dạng UNO (trường có nhiều)
- Khoang bộ não "UNO": khối **5×4 stud (80 × 64)** để chứa bo kích thước UNO (68,6 × 53,3 mm – **TODO đo bo thật của trường**, đang không có trong components.yaml) + mạch động cơ/servo (TODO chọn mạch).
- Đổi lại: nhiều dây dupont bên trong, phải làm tấm bắt bo + kẹp dây trong; không có đầu SH1.0 sẵn → khó "không lộ dây". Hợp **xe S3/ESP32 làm nhiều bộ rẻ**; dùng làm bộ não thay XA003 khi hết bộ kit. Cùng app, cùng giao thức (`protocol/PROTOCOL.md`).
- Số lượng tối đa theo kit: XA004 chỉ 2/bộ → **3 bộ = 6 "bộ não có cổng" (6 xe 2 motor)**; motor 12, servo 180° chỉ **3** (cún vẫy đuôi tối đa 3 con), servo 360° 6. Muốn cả lớp dùng → cần bo UNO/S3 bổ sung.

## 3. CMF (≤ 3 màu kết cấu + màu theo chức năng + 1 nhấn)
Bambu PETG Basic, part đơn sắc ráp lại (hạn chế AMS), mặt dưới Textured PEI. Không hỏi Tuan về cuộn.
| Dùng cho | Màu | Ghi chú |
|---|---|---|
| Kết cấu chính (đế, thân, đầu, đuôi) | **Trắng** | |
| Kết cấu phụ (mũi, tai, bánh) | **Xanh lá** | |
| Bộ não / điều khiển | **Vàng** | trùng ô "Bắt đầu" trong app |
| Chuyển động (khối bánh, servo) | **Xanh dương** | trùng ô lệnh đi/quay |
| Đèn / âm | **Tím** | trùng ô lệnh đèn/kêu; tên màu Tím hãng TODO |
| Điểm nhấn an toàn | **Đỏ** (nút Dừng ở xe S3) | luôn đỏ |
| Mặt/mắt | **Đen** nhỏ | tấm mặt đen 30 × 15 × 4 gắn bằng stud, 2 mắt trắng = lỗ xuyên lộ thân trắng |
→ **6–7 cuộn** (Trắng, Xanh lá, Vàng, Xanh dương, Tím, Đen + Đỏ cho nút Dừng). Bản **tiết kiệm**: bỏ Tím (đèn dùng Vàng) và bỏ Xanh lá (kết cấu phụ dùng Trắng) còn 4–5 cuộn.

## 4. Ba mô hình mẫu (`concepts/`)
| | A – Xe lắp ghép | B – Cún vẫy đuôi | C – Quạt và đèn |
|---|---|---|---|
| Ảnh | `model-car.png`, `model-car-xray.png` (lộ lõi) | `model-dog.png` | `model-fan.png` |
| Gồm | đế 3×5, bộ não 3×3×2, 2 khối bánh 4×2×1 + bánh Ø56, mũi xanh lá, mặt đen, chân trượt Ø22 | đế 7×4, khối servo, bộ não làm thân, đầu 2×2×2, tai, **đuôi gắn đĩa servo** | đế 5×4, bộ não, khối motor 2×3×3, quạt 3 cánh trong vòng chắn, đèn tím + chao |
| Linh kiện kit | 2 motor LA024 + 1 shield thu | 1 servo PG001 180° + LED (1 hub) | 1 motor + 1 LED |
| Vì sao hay | bé thấy "xe của mình chạy" ngay, dạy tiến/lùi/quay | vẫy đuôi là phần thưởng cảm xúc, dạy lặp | gió + đèn: nguyên nhân–kết quả, dạy bật/tắt/chờ |
| Rủi ro | bánh to che mặt (ảnh) | đuôi **trong ảnh mảnh hơn spec** – chi tiết gỡ được phải theo quy tắc 1.2 (thanh đuôi tối thiểu 16 × 32 × 62) | cánh quạt: vòng chắn bắt buộc, cánh mềm/bo 3 mm; lực motor nhỏ (TODO đo) |
Khuyến nghị **bắt đầu bằng B (Cún)**: chỉ cần 1 servo + 1 shield, ít cắm nhất, thưởng cảm xúc cao; A làm tiếp khi có thêm bộ não.

## 5. App iPad (xem `mockups/`)
Khổ ngang **1640 × 1140 (~4:3)**, iPad 10,9" ≈ 227 mm rộng (TODO đúng đời máy) → ≈ 7,2 px/mm: ô lệnh palette **190 px ≈ 26 mm** (≥ 20 mm), ô dải **150 px ≈ 21 mm**, nút Chạy/Dừng **Ø200 px ≈ 28 mm**.
- **m1 Chọn thiết bị bằng hình** – 4 thẻ lớn (xe S3, xe lắp ghép, cún, quạt), chấm xanh + biểu tượng Wi-Fi = sẵn sàng, thẻ chọn viền xanh + dấu tích, 3 icon mẫu ô lệnh của thiết bị.
- **m2 Lập trình xe S3** – sân khấu lưới 6×6 bên trái, **dải 8 ô (2×4)** giữa, **kho 7 ô** hàng dưới, Chạy (xanh) + Dừng (đỏ) tròn to bên phải; chạm ô trong kho = thêm vào ô trống kế tiếp (kéo là tùy chọn), chạm ô dải = bỏ khối đó. Ô Bắt đầu cố định (theo quyết định 2026-11-16).
- **m3 Lập trình cún** – thay lưới bằng ảnh con vật; icon "vẫy đuôi", "đèn", "chờ", "lặp"; **dấu cổng ▲/✦ ở góc ô** khớp ổ cắm trên khối.
- **m4 Làm theo hình** – thẻ thử thách vàng ở trên (ảnh mẫu → dãy ô mẫu + 1–3 sao); dải của bé có **ô bóng mờ** gợi ý ô cần đặt, ô đúng có viền xanh + dấu ✓; kho **chỉ 4 ô** để bớt lựa chọn. Có thể mở rộng: thẻ **lắp** mô hình theo ảnh từng bước (TODO).
- **m5 Thẻ giấy** – khi chỉ có 1 iPad: cả nhóm xếp **thẻ ô lệnh in** (cùng icon, cỡ ~ 50–60 mm) lên thẻ nhiệm vụ trước, rồi **một bé nhập** vào iPad theo lượt (lượt luân phiên, mỗi bé một lần chạm Chạy). Thẻ in A5, TODO thầy cô duyệt.
- Ít chữ: tên ô đọc bằng giọng nói khi chạm (TTS), nút Dừng luôn đỏ và luôn hiện.
- **Kết nối (hạn chế iPad Safari):** không Web Bluetooth/Web Serial → **Wi-Fi + WebSocket** như `PROTOCOL.md`. Xe S3 tự phục vụ app (`robot-<màu>.local`). **CyberBrick XA003 (ESP32-C3)**: cần firmware nói cùng giao thức (MicroPython – TODO kiểm khả thi) và tự phục vụ app hoặc có cổng; iPadOS hỏi quyền "mạng cục bộ", `.local` mDNS cần thử trên iPad của trường (TODO). Nếu app tải từ trang https thì `ws://` bị chặn → để thiết bị tự phục vụ app (http) hoặc dùng `wss`.

## 6. Việc đã sửa sau khi xem ảnh
- Xe: camera đổi sang phía mặt (mặt bị khuất) – bánh Ø56 vẫn che một phần mặt → kỹ sư thử Ø48.
- Cún: tai/mặt đổi sang trục +x, camera nhìn cạnh để thấy đuôi + mặt; đuôi tăng cỡ (ảnh vẫn mảnh hơn spec).
- Quạt: giảm vòng chắn và cánh để lộ khối bộ não và đèn tím (đèn vẫn bị che nửa – render chốt cần camera cao hơn).
- Ổ cắm trong render là chấm tròn trơn: **dấu hình ● ■ ▲ ✦ chưa dựng** trong CAD (ghi trong spec, mockup đã có).
- Mockup: sửa lỗi dán ảnh sai tỉ lệ, ảnh mẫu cắt chặt, chú thích bị chồng, bỏ ký tự đặc biệt font không có.
- Xray `model-car-xray.png`: lõi chỉ là hộp ước lượng theo bbox, **không phải model STEP**.

## 7. Cần quyết (Tuan)
1. **Khớp nối A (stud kiểu Duplo, khuyến nghị)** / B / C(không hợp).
2. **Cách cắm điện:** bé tự cắm phích 1 chiều (cần chế phích) hay thầy cô nối sẵn (khuyến nghị v1 để an toàn, rồi thêm phích khi đã thử).
3. **Mô hình đầu tiên:** B Cún (khuyến nghị) / A Xe / C Quạt.
4. **Pin:** có chấp nhận khối pin Li-ion 7,4 V kín trong khối bộ não, thầy cô sạc – hay dùng nguồn khác (USB-C 5 V, TODO dòng) cho lớp mẫu giáo?
5. **Bộ màu:** 6–7 cuộn hay bản tiết kiệm 4–5 cuộn.
6. **Bo UNO/ESP32:** muốn làm phương án rẻ song song không (cần bo mẫu + mạch động cơ để đo).
7. Câu hỏi còn treo: hệ thống thiết bị trong lớp (số iPad thực tế, có thêm máy không), đời iPad, Duplo của trường có không.

## 8. Kỹ sư phải dựng (sau khi Tuan duyệt)
Bộ chi tiết SolidCraft tham số: gạch n×m×h (stud, vòm khoang), tấm đế, bộ não 3×3×2, khối bánh 4×2×1, khối servo, khối đèn, bánh Ø56, đĩa xoay Ø30; ổ cắm + dấu hình; bàn thử khớp (4 độ ép), bàn thử ống vật nhỏ Ø31,7×57; gate: hộp bao ≥ quy tắc 1.2, thành ≥ 2,0, không cầu > 15 mm, kiểm lắp mọi cặp part; sau đó firmware C3 nói chung giao thức, app chọn thiết bị + ô cổng.
