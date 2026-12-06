# STLab GoEdu – hệ gạch robot STEAM kiểu SPIKE

Hệ gạch in 3D + bộ não ESP32-S3 + khối motor / servo / đèn / cảm biến cắm cáp RJ45, lập trình kéo thả trên máy tính bảng.
Học theo **cách dạy** của LEGO Education SPIKE (Essential → Prime, bản kế thừa Mindstorms) – thiết kế STLab riêng, **không** dùng tên/logo/chi tiết LEGO,
không cần tương thích LEGO (Tuan 2026-12-04).

## Lộ trình (Tuan chốt 2026-12-06)
| Cấp | Tuổi | Tham khảo | Bộ não | Khối | Lập trình |
|---|---|---|---|---|---|
| **0 – mẫu giáo** (đã làm, giữ làm cấp nhỏ nhất) | 5–6 | WeDo 2.0 | ESP32-S3 2 cổng, **pin trong** (bộ não v0.2 chồng 2 tầng) | đèn, servo, motor 030, nút chạm, gạch núm Ø5,10 | khối hình, cô hướng dẫn |
| **A – kiểu SPIKE Essential** (làm tiếp) | 6–10 | SPIKE Essential | **hub có pin sạc bên trong**, 2–4 cổng RJ45, ma trận đèn, loa, gyro | **motor có encoder**, cảm biến màu / khoảng cách / chạm; thêm **Technic in 3D** (thanh, chốt, trục) | khối hình + khối chữ |
| **B – kiểu SPIKE Prime / Mindstorms** (sau A) | 10–14 | SPIKE Prime | hub 6 cổng | motor góc lớn/vừa, cảm biến lực… | khối chữ + Python |

Nguyên tắc: cùng 1 giao thức cổng RJ45 (form-spec mục 3.0) và cùng số gạch (`solidcraft/preschool/brick-system.json`) cho mọi cấp → khối cấp thấp cắm được vào hub cấp cao.

## An toàn
- Hub cấp A có **pin Li-ion 2S bên trong**: BMS + cầu chì sau P+, sạc qua mạch sạc 2S chuẩn (không cắm adapter thẳng), sạc có người trông, không qua đêm.
  Cell đang có là **cell quấn lại vỏ** – kiểm đủ 6 bước (`hardware/power-board-spec.md`) trước khi dùng cho trẻ.
- Cổng RJ45: chỉ cắm khối STLab, **không cắm vào ổ mạng/PoE** (form-spec 3.0). Pin không đi qua RJ45.
- Chi tiết in nhỏ (chốt Technic, núm): cô giám sát khi bé < 6 tuổi thực hành.

## Cấu trúc
`design/` (bước 0) · `solidcraft/preschool/` (hệ gạch + khối cấp 0, skill `stlab-brick-block`, `run_all.py`) · `print/` · `firmware/brain/` (ESP-IDF) ·
`app-tablet/` (web app cài như app) · `protocol/` (giao thức v1 xe lưới – dùng chung với `../block-coding-car` – + v2/v3 bộ não) · `hardware/` · `lessons/` · `docs/`.
Xe lớp 1 (`../block-coding-car`) là dự án anh em: app máy tính bảng dùng lại mô phỏng xe lưới `block-coding-car/app/src/sim.js`.

## Cấp 0 – mẫu giáo (5–6 tuổi, làm từ 2026-12-02 trong block-coding-car)
Mục tiêu: bé **mẫu giáo** tự lắp chi tiết kiểu Lego + kéo thả **theo hình ảnh** trên **máy tính bảng của trường**, dễ thao tác.
- Thiết bị trường: **máy tính bảng** (chạm, kéo bằng ngón tay) → app phải hợp cảm ứng: khối to, ít chữ, chạm thay vì kéo xa.
- Bo mạch: **cả hai** – ESP32-S3 cho xe lập trình (như hiện tại), lõi **CyberBrick XA003** (ESP32-C3, cắm servo/motor
  không hàn) cho mô hình lắp ghép; **app chung**, chọn thiết bị trong app.
- Bước 0 (giao diện): dáng chi tiết lắp ghép + mockup app máy tính bảng → Tuan duyệt ảnh, rồi mới làm GĐ tiếp.
- Tuổi: **5–6 (lớp lá)**. Thiết bị: **1 iPad** (Safari: không Web Bluetooth/Serial → nói chuyện qua Wi-Fi) → học theo nhóm
  quanh 1 máy, cân nhắc thẻ hình giấy để cả nhóm xếp trước.
- Linh kiện: **3 bộ CyberBrick Ultimate Hardware Kit (ZK003)** (mua thêm dần) + nhiều bo **ESP32 dạng UNO** (phương án rẻ).
  Mỗi bộ ZK003 (theo trang cửa hàng Bambu qua kết quả tìm kiếm 2026-12-02 – trang gốc chặn tải, TODO đối chiếu hộp thật):
  chỉ điện tử, không chi tiết in – 4 lõi đa năng (XA003), 2 shield thu, 2 shield phát, 2 LED hub, module công tắc + nút,
  joystick, hộp pin, **2 pin Li-ion 14500 7,4 V 800 mAh** + 1 sạc 7,4 V, 4 lốp cao su, 4 motor DC nhỏ + 4 hộp số,
  1 servo 9 g 180° + 2 servo 9 g 360°, 20 nam châm, lò xo, dây nylon 0,6 mm, 100 vít M2.5×6, 6 LED WS2812.
  → 3 bộ = 12 lõi, 12 motor, 3 servo 180° + 6 servo 360°, 6 pin.
- **An toàn pin:** pin CyberBrick là Li-ion 7,4 V – bé 5–6 tuổi **không tự cắm/sạc pin**; cô sạc, có người trông; hộp pin
  trong khối điện tử phải bắt vít, bé không mở được; pin phồng/móp thì bỏ.
- **Duyệt bước 0 vòng 1 (Tuan 2026-12-02):** khớp nối **tương tự LEGO WeDo 2.0** (gạch System/Technic, không stud 16 mm);
  làm **cả 3 mô hình** (xe, cún vẫy đuôi, quạt + đèn); học sinh **tự cắm jack** (jack 1 chiều có khóa); in nhiều màu thoải mái;
  làm **song song bo ESP32 UNO**; trường không có Duplo/LEGO sẵn. **Giáo viên luôn giám sát khi thực hành**; **jack bắt buộc chỉ cắm được 1 chiều**. Đang làm vòng 2 `design/preschool/`.
- **Duyệt bước 0 vòng 3 (Tuan 2026-12-04):** gạch STLab riêng (không cần tương thích LEGO, học concept LEGO Education), núm 5,10 / ống 6,50, **jack RJ45 8P8C** – thay các mục LEGO/RJ12 bên dưới.
- **Duyệt bước 0 vòng 2 (Tuan 2026-12-02):** gạch tương thích LEGO + **jack RJ12 6P6C 1 chiều** (đồng ý; mua thiết bị thì
  Tuan tự hỏi lại – không tự đề nghị mua thêm); adapter dùng **module RJ12 bán sẵn**; thử độ ép với **LEGO chính hãng Tuan có
  sẵn**; bộ não theo **chuẩn bo chính hãng** (Arduino UNO R3 footprint – nhiều bo ESP32/UNO cùng khuôn; Claude tự tra số);
  **pin là khối riêng** – Tuan mua mạch sạc/BMS + cell tự hàn; ~~2S 18650 tự hàn~~ → **đổi 2026-12-02: dùng chung pin CyberBrick PC003 (14500 2S 7,4 V 800 mAh, giắc XH2.54) cho cả bộ não
  ESP32/UNO** – sạc bằng sạc 7,4 V của bộ, không cần BMS/mạch sạc riêng. Bộ não ESP32/UNO: pin PC003 → công tắc XA007 →
  1 mạch 5 V → chân 5V. **Mạch 5 V: dùng chung Pololu S9V11F5 như xe** (BOM mục 4: Vin 2–16 V, 1,5 A khi Vin ≥ 5 V, có EN) – 1 loại mạch cho cả bộ; cần > 1,5 A (servo lấy 5 V) thì D24V22F5 (2,5 A) hoặc S13V20F5. TODO: pin PC003 có mạch bảo vệ không, dòng xả tối đa
  (components.yaml `cb-pc003-battery-14500`); thời gian chạy với 800 mAh.
  **Cùng ngày Tuan: 800 mAh quá nhỏ → ghép song song + vẫn làm 1 board pin riêng tự đóng** → nháp `hardware/power-board-spec.md` (2S2P 18650, chờ duyệt).
- **Bàn thử độ ép núm LEGO – ĐẠT** (in 2026-12-02, Tuan thử với LEGO chính hãng 2026-12-03): **đã in xong, file ở `backup/20261204-block-coding-car-cu/print/plates-preschool-fit/`**
  (Bambu A1, PETG Basic, lớp 0,2, bù XY = 0). Nguồn `solidcraft/preschool/build_stud_test.py` + `stud-test.sc`.
  - **Núm Ø4,95** (cao 1,8, in núm hướng lên) cắm VÀO gạch LEGO thật: **đạt**. 4,75–4,90 không đạt.
  - **Gạch rỗng ống đáy Ø6,45** (trong 4,8, vách 1,2, gân 0,7 đầy đủ, khe 0,1/bên, in úp): **đạt**. 6,35 / 6,55 / gân 30 % / vách 0,8 không đạt.
  - Đã vào fit-library (`verified`): `lego-stud` → `stlab/lego-stud-male`, `lego-antistud` → `stlab/lego-antistud-tube`.
    Chưa thử: bé tách bằng tay.
  - **STLab ghép STLab (4,95 vào 6,45): hơi lỏng** (Tuan 2026-12-03) → **bàn thử v2 – ĐÃ IN, CHỐT 2026-12-04: núm Ø5,10 + ống Ø6,50 (gân đủ)**
    là cặp tốt nhất → fit-library `stlab-brick-stud` / `stlab-brick-tube`. Không cần tương thích LEGO (Tuan 2026-12-04). Bàn v2:
    **đã in xong, file ở `backup/20261204-block-coding-car-cu/print/plates-preschool-fit-v2/`** (PASS, 21 ph, 7,0 g, không support), nguồn `build_stud_test.py v2`.
    - Tấm núm **5.00 / 5.05 / 5.10** → cắm vào gạch **6.45 đã in** và vào **LEGO thật**.
    - Gạch rỗng **6.50** (gân như cũ), **6.45R**, **6.50R** (gân nhô vào thêm 0,1 mm) → thử với **tấm 4.95 đã in** và **núm LEGO thật**.
    - Mục tiêu: 1 cặp núm/ống vừa chặt cho cả STLab–STLab lẫn LEGO thật; nếu không có cặp chung thì ưu tiên STLab–STLab (form-spec 1.1).
- TODO kỹ thuật: lõi XA003 mặc định điều khiển bằng tay cầm CyberBrick – cần firmware nhận lệnh từ app qua Wi-Fi (kiểm repo
  CyberBrick_Controller_Core).

- **Hệ gạch tham số (2026-12-04)** – skill `stlab-brick-block`: số chung `solidcraft/preschool/brick-system.json` (núm, ống, váy, nắp, vít, mạch RJ45, jack)
  + thư viện `brick_lib.py`; mỗi khối chỉ còn params riêng. **1 lệnh:** `python solidcraft/preschool/run_all.py` (dựng song song + kiểm + cắt lớp + .3mf; `--release` thêm .sc/.step/.blend).
  Đo hàng thật xong → sửa 1 số trong `brick-system.json` → chạy lại là mọi khối/gạch đổi theo.
- **Bộ gạch cơ bản – CHỜ IN** (2026-12-04): `print/plates-preschool-bricks/print-preschool-bricks.3mf` – gạch 2×2, 2×4, 2×6 + tấm 2×4, 4×4 (đỏ, 34 ph, 11,5 g, không cần tô support: nóc in cầu giữa ống).
  Mục đích chính: kiểm gạch **in đứng** (chân ống nằm trên bàn) có chặt hơn gạch thử f650 in úp không. Thử: gạch–gạch, tấm–gạch, gạch lên khối đèn.
- **Khối servo v0.1 – NHÁP, CHỜ IN** (2026-12-04, Tuan chọn 6×8): **48 × 64 × 25,6 mm**, mạch RJ45 nửa trước, servo PG001/PG002 nằm ngang nửa sau
  (trục spline ở giữa bề ngang), tai servo bắt vít vào 2 trụ từ sàn (trụ phía dây có vòm luồn dây), nắp đè tai (khe 0,2) và khoét lỗ cho đỉnh vỏ servo,
  **đĩa xoay Ø30 có 8 núm** (lỗ côn = arm servo đã in thật, vít horn từ trên). Số servo đo trên STL chính hãng, khớp datasheet.
  Nguồn `build_servo_block.py` + `servo-block-params.json`; gate 25/25 PASS; ảnh `design/preschool/servo-block-v0.1.png`; CAD `servo-block.sc` (+ .step, .blend).
  Bàn in `print/plates-preschool-servo/print-preschool-servo.3mf`: p1 thân xanh 41 ph 17,5 g · p2 nắp trắng 22 ph 8,8 g · p3 đĩa vàng 8 ph 2,6 g (tách bàn theo màu, không cần tô support).
  - TODO: vít bắt tai servo (lỗ mồi Ø1,9 sâu 6 – dùng vít kèm servo hay M2 tự ren?); dây servo uốn từ đầu thân về phía mạch qua vòm.
- **Khối motor v0.1 – NHÁP, CHỜ IN** (2026-12-04, phiên tự chạy): **12×7 núm × 9 tấm = 96 × 56 × 28,8 mm**. Motor **030 + hộp số 1 trục
  CyberBrick** (có trong ZK003; hộp số dài 78,9 nên khối to – không dùng N20 vì bộ không có). Mạch RJ45 nửa trước (gờ kê nâng 6,2 để khe trên
  jack vẫn 1,2 khi khối cao 9 tấm), hộp số nằm ngang nửa sau, **thả từ trên xuống**: trục double-D ra mặt sau +Y qua khe vách mở lên
  (bánh che khe), ray trước + gối đỡ dưới hộp số và đuôi motor, nắp đè vỏ hộp số (khe 0,2), chừa 12 mm sau motor cho đầu cắm SH1.0.
  **Bánh (v0.2, 2026-12-06) = bánh in vàng Ø44 × 12, 2 rãnh quấn chun (rộng 3,0 sâu 1,5 – TODO thử chun thật)**, thay mayơ Ø27 + lốp LA027 (lốp chỉ thấp hơn đáy 2,4).
  Lỗ double-D ép số MEC-1 đã in thật (Ø5,53 / vát 3,80), mặt ngoài 4 núm 2×2. Bánh ló dưới đáy khối 7,6 và trên nóc 7,6 → **lắp khối motor ở mép tấm** (bánh ra ngoài tấm), không chồng gạch che bánh.
  Số hộp số/lốp đo trên STL chính hãng. Nguồn `build_motor_block.py` + `motor-block-params.json`; gate 32/32 PASS (gồm kiểm điểm mẫu hộp số
  không xuyên thân/nắp); ảnh `design/preschool/motor-block-v0.1.png`; CAD `motor-block.sc` (+ .step thiếu hộp số/lốp vì lưới hãng không kín, xem .sc/.blend).
  Bàn in `print/plates-preschool-motor/print-preschool-motor.3mf`: p1 thân xanh 58 ph 29,7 g · p2 nắp trắng 39 ph 16,8 g · p3 bánh Ø44 vàng 22 ph 9,4 g (1 bánh/bàn – xe in 2 lần)
  (tổng 1 giờ 59 ph, 55,9 g; không cần tô support – cảnh báo ở sàn z 2,4 là cầu giữa ống).
  - Xe 2 bánh = 2 khối motor (1 khối = 1 motor), xoay 180° cho bánh ra 2 bên, gắn dưới 1 tấm đế; chân đỡ thứ 3 phải cao đúng mức bánh (TODO khối bi đỡ).
  - Dây motor (SH1.0 2P) hàn vào lỗ 2,54 của mạch RJ45 trước khi lắp; 2 dây motor → chân RJ45 **7 + 8** (MOT_A/MOT_B, form-spec 3.0, chốt 2026-12-06), ID 10 kΩ chân 3 → GND. Tháo mayơ khỏi trục dễ hỏng hộp số (ép chặt).
  - TODO in thử: chun đủ bám + không tuột rãnh; lỗ double-D (số MEC-1 cho bánh, nay dùng cho mayơ); hướng cắm đầu SH sau motor (đang chừa 12 mm dọc trục).
- **Gạch thêm cho bộ học sinh – CHỜ IN** (2026-12-04): `print/plates-preschool-bricks/print-preschool-bricks.3mf` p2: gạch 2×8, tấm 2×6, tấm 6×6
  (đỏ, 37 ph, 12,3 g, không cần tô support) · p3 **tấm đế 16×16** (127,8 × 127,8, phẳng dày 2,0 + núm, không ống đáy – chỉ gắn lên; 105 ph, 44,8 g,
  bàn riêng). p1 (bàn thử gạch cơ bản) giữ nguyên. Tấm đế dày 2,0: TODO in thử cong vênh.
- **Bộ não – ĐỀ XUẤT, chưa dựng** (2026-12-04): `design/preschool/brain-options.md` – A XA003 + XA004 / B ESP32 dạng UNO / C bo tự làm 4 jack;
  khuyến nghị **A, 2 cổng RJ45 (trước + sau), khối 6×8 × ~14 tấm, pin PC003 + XA007 ở khối pin riêng**. Chờ Tuan chọn.
- **Khối đèn v0.2 (v0.3 = cùng hình, dựng bằng brick_lib) – NHÁP, CHỜ IN** (2026-12-04): **6×6 núm (47,8 × 47,8), cao 25,6 = 8 tấm**; jack RJ45 trên **mạch ra chân bán sẵn bản NGANG**
  (robotbit.vn "Mô-đun chuyển đổi cổng Ethernet RJ45", bo 34 × 28 × 1,6, lỗ 1,0 bước 2,54) – Tuan đổi 2026-12-04 vì hàn thẳng chân jack không có khung rất khó.
  Nguồn `solidcraft/preschool/build_light_block.py` + `light-block-params.json`. Gate hình học 16/16 PASS. Ảnh duyệt `design/preschool/light-block-v0.2.png`.
  CAD `solidcraft/preschool/light-block.sc` (+ `.step`, `.blend`). Bàn in `print/plates-preschool-light/print-preschool-light.3mf`: p1 thân tím 35 ph 14,6 g, p2 nắp trắng 18 ph 7,3 g.
  **Không cần tô support:** printability báo sàn z 2,4 (1227 mm²) nhưng sàn được 25 ống + gân đỡ, khoảng hở xa nhất ~2,4 mm → in cầu được.
  - Bo nằm trong **ô định vị** (khe +0,2) trên **gờ kê cao 3** (chỗ cho mối hàn dưới bo), mép trước bo sát vách trước, jack ló qua khe chữ U (thân jack + 0,2).
    Chưa dùng 2 lỗ Ø3 của bo (shop ghi "cách 11–28 mm", chưa rõ) – nắp chặn trên jack (khe 1,2 → băng keo xốp 1 mm).
  - **Hàn dây vào lỗ 2,54 của bo trước khi lắp; không hàn hàng header đực chĩa xuống** (dài hơn gờ kê). Cần 4–5 dây: 5 V (1,2), GND (4,5), DIN (6), ID (3) + điện trở ID.
  - Thân–nắp: gờ 1,0 × 1,5 / rãnh +0,2, **2 vít M2.5×6 BHCS từ đáy** (lục giác chữ L 1,5) ăn vào nắp tự ren Ø2,4. LED KB003 trong cột vuông, túi sáng Ø8 trên nắp.
  - Tuan mua **bo trần bản ngang + tự hàn jack RJ45 90 độ đã đặt** (tiết kiệm). Trước khi hàn: ướm jack vào bo xem 8 chân + 2 chốt lọt lỗ, mặt jack ra đúng mép bo.
  - Giả định cần đo: bo bản ngang cũng 34 × 28; jack nằm giữa cạnh 34; mặt jack bằng mép bo; jack ~15,3 × 13,4 (cộng đồng).
  - Thử khi in: núm nắp ghép gạch STLab · váy kẹp núm · nắp ráp gờ–rãnh · vít bắt chặt · (khi có mạch) bo lọt ô + jack khớp khe.

- **Khối bộ não v0.2 – PIN NẰM TRONG, NHÁP, CHỜ DUYỆT ẢNH** (2026-12-06, Tuan: như WeDo 2.0, cho gọn; chọn chồng 2 tầng): **79,8 × 79,8 × 60,8 mm** (10×10 núm, 19 tấm)
  = **khay pin** 25,6 (váy kẹp núm; 2 cell 18650 nằm dọc nửa trước trên 3 gối đỡ, BMS 10×45×2 trong rãnh giữa 2 cell, mạch sạc USB-C nằm dọc nửa sau – cổng ra vách sau)
  + **tầng mạch** 35,2 (giữ nguyên bố trí v0.1; sàn đặc có rãnh ăn gờ khay; lỗ luồn dây pin Ø6; cửa sổ công tắc nguồn vách sau – NHÁP) + nắp.
  4 vít M2.5×6 từ đáy khay vào sàn tầng mạch; 2 vít nắp bắt từ **mặt dưới** sàn tầng mạch (tháo khay mới thấy). Xốp 3 mm dưới sàn tầng mạch ép cell.
  Gate PASS (gồm điểm mẫu cell/BMS/sạc không xuyên khay/tầng mạch). Bàn `print/plates-preschool-brain/`: p0 khay 66 ph 31,8 g · p1 tầng mạch 79 ph 46,5 g · p2 nắp 46 ph 19,9 g
  (tổng 3 giờ 11 ph, 98,2 g; cảnh báo sàn khay z 2,4 = cầu giữa ống, không cần tô support). Ảnh `design/preschool/brain-block-v0.2.png`, `brain-tray-v0.2.png`.
  - Tuan duyệt ảnh v0.2 (2026-12-06: bé 5 tuổi lắp giỏi, có cô hỗ trợ – cao 60,8 OK). Công tắc: khuyến nghị **nút nhấn kim loại tự giữ có vòng LED Ø12/16** (LED 5–6 V) –
    Tuan chưa có; khi mua về sẽ **dời cửa sổ công tắc xuống vách sau khay pin** (cạnh USB-C, đủ chỗ thân nút ~25 mm; tầng mạch vướng anten DevKit).
  - TODO: kích thước mạch sạc (đang số giữ chỗ 22 × 17), kích thước nút nguồn (Ø lỗ + dài thân), đo Ø + dài cell thật + lá niken, vị trí LED báo sạc (lỗ nhìn).
  - Thứ tự lắp: cell + BMS + sạc vào khay, luồn dây P+/P− lên lỗ → mạch vào tầng mạch → vít nắp từ dưới sàn → úp tầng mạch lên khay → vít khay từ đáy.
- **Khối bộ não v0.1 (thay bằng v0.2)** (2026-12-04, Tuan chốt **ESP32-S3**; bộ não UNO làm sau; driver **L9110S** có sẵn): **80 × 80 × 35,2 mm** (10×10 núm, 11 tấm),
  2 mạch RJ45 cạnh nhau mặt trước (cổng A ▲ / B ★, gờ kê 13 → jack sát nắp), DevKit ESP32-S3-DevKitC-1 **nằm ngửa** (chân lên, cắm Dupont từ trên) trên khay có viền,
  cửa sổ USB + lỗ dây pin ở vách trái, L9110S cắm đứng vào rãnh vách sau. Gate 21/21. Ảnh `design/preschool/brain-block-v0.1.png`; CAD `brain-block.sc` (+ .blend;
  .step thiếu thân do bước làm sạch lưới của export – thân kín trong SolidCraft). Bàn `print/plates-preschool-brain/`: thân 78 ph 40,8 g · nắp 46 ph 19,9 g.
  - Số DevKit đo từ STEP chính hãng (module 3,1 trên PCB, micro-USB 2,8 lồi mép 1,0, header dưới 8,5): bo nằm ngửa **tì lên vỏ module, đệm in 0,4** (bỏ kê xốp 3,5).
  - TODO đo: chiều cao Dupont + bán kính uốn dây, module L9110S (đang chừa 31 × 23,5 × 12), vị trí khối pin.
  - L9110S (shop): 2,5–12 V, 800 mA liên tục/kênh – TODO dòng kẹt motor vàng/030 thật trước khi cấp 7,4 V.

- **Khối cảm biến chạm v0.1 – NHÁP, CHỜ IN** (2026-12-04, phiên tự chạy): **6×8 núm × 8 tấm = 48 × 64 × 25,6 mm** (6×6 không đủ chỗ: mạch RJ45 + bo nút 29 mm
  đụng trụ vít). Mạch RJ45 nửa trước; **nút CyberBrick XA008** (có trong ZK003) nằm phẳng nửa sau, bắt **2 vít M2.5×6 từ trên** qua 2 lỗ Ø2,7 của bo vào 2 trụ tự ren;
  **mũ nút cam Ø20** nhô 2,0 trên nắp (cao hơn núm), gờ chặn Ø23 dưới nắp → mũ không rơi ra (không chi tiết rời nhỏ), tì lên đỉnh nút, khe 0,2 khi nhả.
  Số nút đo lát cắt STL chính hãng (PCB 29 × 13 × 1,6, đỉnh nút cao 10,0 trên PCB, đầu SH1.0 dưới PCB 3,1). Nguồn `build_touch_block.py` + `touch-block-params.json`;
  gate 35/35 PASS (gồm điểm mẫu nút thật không xuyên thân/nắp); ảnh `design/preschool/touch-block-v0.1.png`; CAD `touch-block.sc` (+ .blend; .step thiếu nút giả – lưới hãng).
  Bàn `print/plates-preschool-touch/print-preschool-touch.3mf`: p1 thân + mũ cam 42 ph 18,7 g · p2 nắp trắng 21 ph 8,6 g (không cần tô support – cầu sàn giữa ống).
  - Dây: cắt cáp SH1.0 của nút, hàn vào mạch RJ45: SIG → chân 6 (SIG_A), GND → 4/5, điện trở ID 2,2 kΩ chân 3 → GND (đề xuất, `hardware/brain-wiring.yaml`).
  - TODO in thử: hành trình nút (STL không có) – mũ có đủ ấn không; mũ xoay/kẹt trong lỗ Ø20,4; vít M2.5 ăn vào trụ tự ren (bo XA008 dày 1,6).
- **Giao thức v3 – sự kiện chạm (ĐỀ XUẤT)**: `protocol/PROTOCOL.md` mục 10–11 – `dev:"button"`, khối `when_touch` mở đầu chuỗi thứ 2 (≤ 2 chuỗi), thông điệp `event`,
  chạm khi đang chạy thì bỏ qua (không xếp hàng), chờ chạm tối đa 5 phút; bản tham chiếu `make_golden_v3.py` → `golden-v3.json` 22 ca; v1/v2 không đổi.
- **Giáo án 12 bài + bài 3b "Khi chạm"**: `lessons/preschool/` (35 ph, 6 pha, cô quan sát – không nhân vật/tự đánh giá; sao chỉ báo hoàn thành). TODO: mã MT bài 1, 2, 3b, 6, 7, 8, 11, 12.
- **Firmware bộ não v0.1 – BUILD PASS, CHƯA NẠP** (2026-12-04, phiên tự chạy, `coder`): `firmware/brain/` (ESP-IDF 5.5.4, ESP32-S3): thông dịch v2 + v3, đọc ID cổng ADC,
  servo LEDC 50 Hz, L9110S PWM 20 kHz (duty tối đa 60 % – TODO theo motor), WS2812 RMT, nút chạm → `event`, nút Dừng, Wi-Fi STA/AP `brain-<màu>`, mDNS, app nhúng gzip từ `app-tablet/dist`, WS, OTA.
  Gate `..\.venv-host\Scripts\python.exe -m pytest -q tests` 87/87 (golden v2 27 + v3 22 ca) + `build.ps1` (bin 1,0 MB, 24 % slot OTA). Gate xe cũ 45/45 vẫn PASS.
  TODO: điện trở ID + ngưỡng, chia áp pin (từ chối chạy < 6600 mV – chỉ cắm USB sẽ báo pin yếu), chiều quay motor, LED trên bo GPIO38/48 theo bản DevKit, công tắc nguồn cổng.
- **Sơ đồ dây bộ não (đề xuất)** `hardware/brain-wiring.yaml` – chân GPIO cho firmware bộ não; motor ra chân RJ45 7/8 (Tuan chốt 2026-12-06).
- **App máy tính bảng v0.3 – XONG (mô phỏng), CHỜ THỬ TRÊN MÁY** (2026-12-04, phiên tự chạy; opencode làm, `coder` sửa giao diện): (a) **chặn Chạy khi khung Lặp rỗng**
  (khối rung + viền đỏ + đọc "Khung lặp còn trống"); (b) thẻ m1 thứ 5 **"Cún chạm là vẫy"** – 2 dải (chính + "Khi chạm ●" cổng C), mô phỏng chạm, giao thức v3;
  (c) **m5 thẻ giấy**: menu giáo viên → "In thẻ giấy" → trang A4 SVG, thẻ 45 × 45 mm (4 × 5/trang), in bằng trình duyệt; (d) nhấn giữ 300 ms kéo đổi chỗ khối.
  Gate `node --test "tests/*.test.mjs"` 82/82 (52 cũ + 30 mới `tests/v03.test.mjs`, gồm golden-v3). Spec `app-tablet/spec-app-tablet-v03.md`. Ảnh `app-tablet/review/v03-*.png` (chỉ trên máy).
  Lưu ý: bố cục 2 dải dùng CSS `:has()` – cần Safari/Chrome đời mới trên máy tính bảng (TODO thử iPad trường).
- **App máy tính bảng v0.2 – XONG (mô phỏng), CHỜ THỬ TRÊN MÁY** (2026-12-04): `app-tablet/` – web app **cài như app** trên iPad (Safari → Chia sẻ →
  Thêm vào MH chính) và Android (Chrome → Cài đặt ứng dụng), biểu tượng logo-circuit, khổ ngang. 4 màn theo mockup m1–m4: chọn bạn robot, xe trên lưới,
  mô hình có cổng (cún/quạt/xe lắp ghép, hình cổng ▲★●■, hoạt ảnh), làm theo hình (✓ + sao); menu giáo viên nhấn giữ 1 s (cấp 1–3, địa chỉ, thử thách).
  Giao thức **v2 bộ não** (`protocol/PROTOCOL.md` mục 6–9, `make_golden_v2.py`, 27 ca). Gate `node --test "tests/*.test.mjs"` 52/52, gz 58 KB.
  Build: `python app-tablet/build.py` → `dist/` (nhúng vào firmware thiết bị). Chưa: kéo đổi chỗ khối, thẻ giấy m5, thử với thiết bị thật (bộ não chưa có firmware).
- **Hướng dẫn học theo LEGO Education** (2026-12-04): `docs/reports/Bài học LEGO Education cho STLab.md` – khung bài 35 ph 6 pha, chuỗi 12 bài, quản lý lớp, không chép IP.

## Câu hỏi chờ Tuan
- ~~(2026-12-04, từ báo cáo bài học) sao / khối cảm biến / nhân vật + biểu tượng tự đánh giá / bộ não~~ → **Tuan trả lời 2026-12-04:**
  sao = chỉ báo hoàn thành (3 sao khi xong, không tính lần thử/thời gian, không lưu, không so sánh), cô hướng dẫn bé đang vướng;
  **sẽ làm khối cảm biến** (bài "khi chạm", giao thức thêm sự kiện); **không dùng nhân vật dẫn chuyện / biểu tượng tự đánh giá** (cô quan sát);
  **bộ não = ESP32** – chốt **bo ESP32 dạng UNO** (phương án B; Arduino UNO R3 không có Wi-Fi nên không dùng được với máy tính bảng).
- ~~Bo ESP32 dạng UNO / driver~~ → Tuan 2026-12-04: **ESP32-S3** (các ESP32 khác sau; UNO là bộ não riêng làm sau khi S3 ổn), driver **L9110S**, motor nhiều loại (vd motor vàng ~70 × 22 × 19).
- (2026-12-04) Mạch RJ45 ra chân **bản ngang** về: đo bo rộng × sâu, jack nằm ở cạnh nào + lệch tâm bao nhiêu, mặt jack lồi khỏi mép bo bao nhiêu, thân jack cao, vị trí 2 lỗ Ø3 (mm). Jack lẻ 90 độ đã đặt: không cần dùng cho khối đèn nữa.
- (2026-12-04) Tuan đang mua jack **RJ45 8P8C không LED, không biến áp, cong 90 độ** (Thế Giới Module; đã đổi từ loại 180 độ) → bo jack **nằm phẳng**, jack ló ra mặt bên khối. Hàng về: đo thân jack rộng × cao × sâu + khoảng cách chân + lẫy trên/dưới (mm) → vẽ khối đèn 4×4 núm × 2 tầng.

- ~~(2026-12-04) Lốp LA027 chỉ thấp hơn đáy 2,4 mm~~ → **Tuan chọn 2026-12-06: bánh in Ø44 + chun** (khối motor v0.2, đặt được lên 1 tấm).
- (2026-12-04) Khối motor 96 × 56 mm (hộp số 030 dài 78,9) có to quá cho bé không? Phương án gọn hơn: để đuôi motor ló ra ngoài khối (khối 8×7).
- (2026-12-04) Bộ não: chọn A / B / C (`design/preschool/brain-options.md`)? Bản 1 chỉ 2 cổng RJ45 được không? Pin: khối PC003 + XA007 hay board 2S2P tự đóng?
- (2026-12-04) Đầu cắm SH1.0 sau motor 030: cáp cắm dọc trục hay ngang? (đang chừa 12 mm dọc trục)
- ~~(2026-12-04) Chân RJ45 cho motor 7/8 + điện trở ID~~ → **Tuan đồng ý 2026-12-06** (form-spec 3.0 đã đổi).
- (2026-12-04) **Khối motor vàng TT chưa dựng** → Tuan 2026-12-06: tra datasheet trên web (làm sau khối pin).
- (2026-12-04, phiên tự chạy) Khối cảm biến 6×8 (cùng cỡ khối servo) được không, hay muốn khối nhỏ hơn (6×6 cao 12 tấm, nút chồng trên mạch RJ45)?

- (2026-12-06) **Khối pin** (`hardware/power-board-spec.md` mục "Hàng đã về"): cell nhận về là **cell quấn lại vỏ** (nhãn 3500 mAh sai so với ICR18650H 2100–2200 mAh) –
  kiểm đủ 6 bước rồi báo kết quả (áp, cân nặng, dung lượng đo từng cell). Đo bo BMS JH-886108 (dài × rộng × dày, lá niken) + đọc chữ trên chip U1.
  Mạch sạc 2S 4A đang mua → khi về: chỉnh được dòng xuống ≤ 1 A không, áp vào (USB-C/DC), tên chip, kích thước bo. BMS đo 10 × 45 mm.
  ~~Khối pin riêng + dây XH2.54~~ → Tuan 2026-12-06: **pin nằm trong bộ não** (bộ não v0.2), không cần dây pin ngoài.
- ~~Bộ não v0.2 duyệt ảnh~~ → Tuan duyệt 2026-12-06. Còn: khi mạch sạc về – kích thước bo + vị trí cổng/LED; nút nguồn LED (Ø lỗ, dài thân) khi mua.
- (2026-12-06) **Cấp A – bước 0 đang làm** (`design/level-a/brief.md`, hub 4 cổng theo khuyến nghị – Tuan muốn 2 cổng thì báo): chờ contact sheet 3 dáng hub + motor encoder + cảm biến màu/khoảng cách.

## Lịch sử sửa
- 2026-12-06: Tuan chốt **pin nằm trong bộ não ở mọi cấp** → bộ não v0.2 chồng 2 tầng (khay pin + tầng mạch + nắp, 79,8 × 79,8 × 60,8), gate PASS, 3 bàn 3 giờ 11 ph 98,2 g; bỏ khối pin riêng (→ backup).
- 2026-12-06: **tách khỏi `block-coding-car` thành dự án STLab GoEdu** (Tuan: hệ giống SPIKE, cấp A → B, bản mẫu giáo giữ làm cấp 0); chuyển design/preschool,
  solidcraft/preschool, print preschool, firmware/brain, app-tablet, protocol, lessons/preschool, docs LEGO Education, hardware bộ não + pin. Gate sau khi chuyển:
  app-tablet 82/82, firmware brain 87/87, khối chạm dựng lại PASS. Khối pin riêng (nháp) bỏ – pin nằm trong bộ não.
- 2026-12-06: Tuan chốt chân RJ45 motor 7 + 8 + điện trở ID (form-spec 3.0, brain-wiring.yaml; firmware đã khớp sẵn); khối motor v0.2 – **bánh in Ø44 + 2 rãnh chun**
  thay mayơ Ø27 + lốp LA027 (bánh thấp hơn đáy khối 7,6 → đặt lên 1 tấm vẫn chạm đất), gate PASS; khối pin: soi cell + BMS về (power-board-spec).
- 2026-12-04 (tự chạy b): khối cảm biến chạm v0.1 (6×8 × 8 tấm, XA008 + mũ Ø20) gate 35/35, 2 bàn 63 ph 27,3 g; giao thức v3 đề xuất (golden-v3 22 ca);
  13 giáo án mẫu giáo; sơ đồ dây bộ não đề xuất; ảnh bộ não v0.1 render lại theo số DevKit mới; README trỏ bàn thử núm vào backup.
- 2026-12-04: khối bộ não v0.1 (ESP32-S3 + 2 RJ45 + L9110S, 10×10 × 11 tấm) gate 21/21; brick_lib hỗ trợ nhiều mạch RJ45 cạnh nhau.
- 2026-12-04: giao thức v2 bộ não + app máy tính bảng v0.2 (web app cài như app iOS/Android, m1–m4, 52/52); báo cáo bài học LEGO Education → hướng dẫn học STLab.
- 2026-12-04 (tự chạy): khối motor v0.1 (12×7 × 9 tấm, hộp số 030 nằm ngang, mayơ in + lốp LA027, lỗ double-D MEC-1) gate 32/32, 3 bàn 1 giờ 58 ph 51,8 g;
  `rj45_pocket(under=)` cho khối cao hơn 8 tấm (khối cũ không đổi).
- 2026-12-04 (tự chạy): gạch 2×8, tấm 2×6, 6×6 (p2 37 ph 12,3 g) + tấm đế 16×16 phẳng (p3 105 ph 44,8 g; gạch 16×16 đủ ống làm SolidCraft treo); đề xuất bộ não `brain-options.md`.
- 2026-12-04: khối servo v0.1 (6×8, servo nằm ngang sau mạch RJ45, đĩa xoay 8 núm) gate 25/25, 3 bàn 71 ph 28,9 g; render_block.py + make_sheet.py dùng chung.
- 2026-12-04: tách thư viện hệ gạch (brick-system.json + brick_lib.py + run_all.py, skill stlab-brick-block); khối đèn v0.3 dựng lại bằng thư viện (cùng hình); bộ gạch cơ bản 5 loại chờ in.
- 2026-12-04: khối đèn v0.2 – đổi sang mạch RJ45 ra chân bản ngang 34 × 28 (Tuan: hàn chân jack trần khó), khối 6×6 núm × 8 tấm, ô định vị bo trên gờ kê 3; gate 16/16, cắt lớp 53 ph 21,9 g không support.
- 2026-12-04: khối đèn v0.1 – hàn dây thẳng vào jack (bỏ PCB/module), bệ jack in liền thân, cao 8 tấm; gate 18/18, cắt lớp 41 ph 12,9 g không support.
- 2026-12-04: khối đèn v0 nháp (4×4 × 7 tấm, jack RJ45 số cộng đồng, LED KB003, 2 vít đáy) – gate 14/14, cắt lớp 36 ph 11 g không support.
- 2026-12-04: Tuan chốt gạch STLab núm Ø5,10 / ống Ø6,50 (fit-library); bỏ mục tiêu tương thích LEGO (chỉ học concept LEGO Education); jack RJ12 → RJ45 8P8C (form-spec mục 3.0, lưu ý PoE).
- 2026-12-03: STLab–STLab hơi lỏng → bàn thử núm v2 (núm 5,00–5,10; ống 6,50; gân nhô 0,1).
- 2026-12-03: bàn thử núm LEGO đạt – núm Ø4,95, ống đáy Ø6,45 (gân đủ, vách 1,2) → fit-library verified.
- 2026-12-02: mở rộng bản mẫu giáo – máy tính bảng của trường, chi tiết kiểu Lego, S3 + CyberBrick XA003, app chung; bắt đầu bước 0.
