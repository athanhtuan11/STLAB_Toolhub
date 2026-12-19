# STLab GoEdu – hệ gạch robot STEAM kiểu SPIKE

Hệ gạch in 3D + bộ não ESP32 (DevKitC V4 WROOM-32D, từ 2026-12-16) + khối motor / servo / đèn / cảm biến cắm cáp RJ45, lập trình kéo thả trên máy tính bảng.
Học theo **cách dạy** của LEGO Education SPIKE (Essential → Prime, bản kế thừa Mindstorms) – thiết kế STLab riêng, **không** dùng tên/logo/chi tiết LEGO,
không cần tương thích LEGO (Tuan 2026-12-04).

## Lộ trình – 3 cấp, mỗi cấp 1 thư mục (Tuan chốt 2026-12-06)
| Cấp | Thư mục | Tuổi | Tham khảo | Hub | Khối | Lập trình |
|---|---|---|---|---|---|---|
| **1 – Mẫu giáo** (đã làm) | `level-1-preschool/` | 5–6 | WeDo 2.0 | **hub chung** `hub/` | đèn, servo, motor 030, motor vàng TT, nút chạm, gạch núm Ø5,10 | khối hình, cô hướng dẫn |
| **2 – STLab SPIKE Essential** (Technic v0.1 2026-12-14) | `level-2-essential/` | 6–10 | SPIKE Essential | **hub chung** `hub/` | **motor có encoder**, cảm biến màu / khoảng cách / chạm; **Technic in 3D** (thanh, chốt, trục) | khối hình + khối chữ |
| **3 – STLab SPIKE Prime** (sau cấp 2) | `level-3-prime/` | 10–14 | SPIKE Prime / Mindstorms | **hub chung** `hub/` (thiếu cổng → khối chia cổng / 2 hub, TODO) | motor góc lớn/vừa, cảm biến lực… | khối chữ + Python |

**1 hub chung cho cả 3 cấp** (Tuan 2026-12-14): `hub/` – ESP32-DevKitC V4 (WROOM-32D, Tuan chốt 2026-12-16, đổi từ S3), pin 2S trong, 4 cổng RJ45, ma trận đèn 5×5, 2 nút, loa (bỏ gyro – hết chân I2C); v0.2 16×10 núm = 127,8 × 79,8 × 60,8. Cấp chỉ khác khối ngoại vi, bài học và chế độ app (cấp 1 ẩn bớt nút/ma trận).
Bộ não riêng cấp 1 (2 cổng, v0.1/v0.2) đã chuyển vào `claude-workspace/backup/20261214-dong-bo-1-hub/` – không dùng nữa; "bộ não" trong tài liệu cũ = hub.
Tên cũ trong lịch sử/memory: cấp 0 = cấp 1 mẫu giáo, cấp A = cấp 2, cấp B = cấp 3.
Nguyên tắc: cùng 1 giao thức cổng RJ45 (form-spec mục 3.0) và cùng số gạch (`level-1-preschool/solidcraft/brick-system.json`) cho mọi cấp → khối cấp thấp cắm được vào hub cấp cao.
"SPIKE" là nhãn hiệu LEGO – chỉ dùng làm tên nội bộ; khi đăng/bán ra ngoài cần tên khác (TODO Tuan chọn).

## An toàn
- Bộ não/hub mọi cấp có **pin Li-ion 2S bên trong**: BMS + cầu chì sau P+, sạc qua mạch sạc 2S chuẩn (không cắm adapter thẳng), sạc có người trông, không qua đêm.
  Cell đang có là **cell quấn lại vỏ** – kiểm đủ 6 bước (`hardware/power-board-spec.md`) trước khi dùng cho trẻ.
- Cổng RJ45: chỉ cắm khối STLab, **không cắm vào ổ mạng/PoE** (form-spec 3.0). Pin không đi qua RJ45.
- Chi tiết in nhỏ (chốt Technic, núm): cô giám sát khi bé < 6 tuổi thực hành.

## Cấu trúc
- `level-1-preschool/` · `level-2-essential/` · `level-3-prime/` – mỗi cấp: `design/` (bước 0), `solidcraft/`, `print/`, `lessons/`, `README.md`.
- Dùng chung mọi cấp (thư mục gốc): **`hub/`** (design, solidcraft, print) · `app-tablet/` (web app cài như app) · `protocol/` (v1 xe lưới – dùng chung với `../block-coding-car` – + v2/v3 bộ não) ·
  `firmware/brain/` (ESP-IDF – firmware của hub, tên thư mục cũ) · `hardware/` (sơ đồ dây, pin) · `docs/` (nghiên cứu LEGO Education).
- Hệ gạch (`brick_lib.py` + `brick-system.json`) đang ở `level-1-preschool/solidcraft/`; cấp 2 dùng lại từ đó (khi cấp 2 dựng CAD thì cân nhắc dời ra `common/`).
- Xe lớp 1 (`../block-coding-car`) là dự án anh em: app máy tính bảng dùng lại mô phỏng xe lưới `block-coding-car/app/src/sim.js`.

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
- (2026-12-04) Bộ não: chọn A / B / C (`level-1-preschool/design/brain-options.md`)? Bản 1 chỉ 2 cổng RJ45 được không? Pin: khối PC003 + XA007 hay board 2S2P tự đóng?
- (2026-12-04) Đầu cắm SH1.0 sau motor 030: cáp cắm dọc trục hay ngang? (đang chừa 12 mm dọc trục)
- ~~(2026-12-04) Chân RJ45 cho motor 7/8 + điện trở ID~~ → **Tuan đồng ý 2026-12-06** (form-spec 3.0 đã đổi).
- ~~(2026-12-04) Khối motor vàng TT chưa dựng~~ → **dựng v0.1 từ datasheet 2026-12-06** (`level-1-preschool/README.md`). Còn: hàng về thì đo trục cao bao nhiêu so với giữa hộp số, kẹp motor có rộng hơn hộp số 1,9/bên như bản vẽ không, tai cao bao nhiêu; vít M2 giữ bánh dài bao nhiêu.
- (2026-12-04, phiên tự chạy) Khối cảm biến 6×8 (cùng cỡ khối servo) được không, hay muốn khối nhỏ hơn (6×6 cao 12 tấm, nút chồng trên mạch RJ45)?

- (2026-12-06) **Khối pin** (`hardware/power-board-spec.md` mục "Hàng đã về"): cell nhận về là **cell quấn lại vỏ** (nhãn 3500 mAh sai so với ICR18650H 2100–2200 mAh) –
  kiểm đủ 6 bước rồi báo kết quả (áp, cân nặng, dung lượng đo từng cell). Đo bo BMS JH-886108 (dài × rộng × dày, lá niken) + đọc chữ trên chip U1.
  Mạch sạc 2S 4A đang mua → khi về: chỉnh được dòng xuống ≤ 1 A không, áp vào (USB-C/DC), tên chip, kích thước bo. BMS đo 10 × 45 mm.
  ~~Khối pin riêng + dây XH2.54~~ → Tuan 2026-12-06: **pin nằm trong bộ não** (bộ não v0.2), không cần dây pin ngoài.
- ~~Bộ não v0.2 duyệt ảnh~~ → Tuan duyệt 2026-12-06. Còn: khi mạch sạc về – kích thước bo + vị trí cổng/LED; nút nguồn LED (Ø lỗ, dài thân) khi mua.
- ~~Cấp 2 bước 0 – dáng hub / motor / app / kết nối~~ → **Tuan chốt 2026-12-09:** hub **C "Bậc thang"**, motor encoder = **motor TT + đĩa encoder**,
  app bố cục **B "Hub ở giữa"**, kết nối **Wi-Fi** như cấp 1. Câu nhỏ Claude tự chọn mặc định: hub **2 nút (Chạy + Chọn)** như ảnh, màu 4 cổng giữ như ảnh (đổi được sau).
- (2026-12-06, đã trả lời 2026-12-09 – giữ để tra) **Cấp 2 – bước 0 XONG, chờ Tuan duyệt ảnh** `level-2-essential/design/contact-sheet.png` (+ `design-spec.md`):
  1. Hub: **C "Bậc thang"** (khuyến nghị – mặt dốc 45° đưa ma trận + nút lên tầm mắt; nhược: vỏ 2 mức, tháp sau 31,9 vừa khít DevKit 25,4) /
     **A "Phiên ngang"** 12×8 (dự phòng – cùng đế, cùng ruột với C, dễ in nhất) / **B "Khối vuông"** 10×10 (cùng chân bộ não cấp 1, nhưng cổng chen 2 hàng)?
  2. Hub 2 nút (Chạy + Chọn) hay 1 nút Chạy?
  3. Motor encoder: N20 có encoder hay motor TT + đĩa encoder? (khoang 40×24×24 có thể cần khối 4 tầng)
  4. Màu 4 cổng ▲★●■: giữ như ảnh hay đồng bộ cấp 1?
- (2026-12-06) **App cấp 2 – bước 0 XONG, chờ duyệt ảnh** `level-2-essential/design/app-contact-sheet.png` (+ `app-design-spec.md`, 15 màn mockup):
  1. Bố cục: **B "Hub ở giữa"** (khuyến nghị – hình hub + 4 cổng luôn trên màn soạn, bé thấy khối nào cắm cổng nào; nhược: chương trình dài phải cuộn) /
     **C "Kho dưới"** (dự phòng – giống app cấp 1 nhất, dễ code) / **A "Xưởng ngang"** (kho trái, cổng là dải chip ở đáy)?
  2. Hub cấp 2 nối **Wi-Fi** (như cấp 1, iPad Safari không có Web Bluetooth) hay BLE? Claude khuyên giữ Wi-Fi.
  3. Khối điều khiển (Lặp/Chờ/Nếu) giữ vàng như cấp 1 hay đổi màu cho khỏi trùng vàng "bộ não"?

- (2026-12-09) **Hub cấp 2 v0.1 – Tuan duyệt ảnh 2026-12-09 ("A")** `level-2-essential/design/hub-v0.1.png` (111,8 × 79,8 × 60,8, 2 tầng). Hàng về thì đo:
  nút Ø12 (ảnh shop đủ số – thân 19,5, ren 11,8): chỉ còn **ốc** (bề rộng giác, dày); module L9110: **bề dày cả linh kiện + header ở cạnh nào**. Ảnh v0.1: **Tuan duyệt 2026-12-09**.
  Chưa chọn: module ma trận 5×5 (đang ô vuông 3,0 bước 4,4), loa, gyro (khoang 17,8 × 27). Khối motor TT + encoder: dùng **đĩa encoder 1 kênh quang** (1 tín hiệu → chân SIG_A 6, không đổi giao thức) – Tuan có loại nào?

- (2026-12-12, cập nhật 2026-12-14) **Số linh kiện thật (đo cho bộ não cũ) → đưa vào hub v0.2.** Bàn in thử lắp bộ não đã chuyển vào backup (không in); bàn thử lắp cho hub làm lại khi hub v0.2 có số thật. Còn chờ Tuan:
  1. ~~Mạch RJ45 ra chân bản ngang: đo bo 33 × 27~~ → Tuan đo 2026-12-12: thân jack 14,4 (cao 16 tính cả bo 1,6), đã vào `brick-system.json`. Còn lại (giữ để tra): đo bo 33 × 27 – **"cao 27" là đo gì?** (thân jack chuẩn ~13–16; nếu 27 tính cả chân header dưới bo thì đo riêng thân jack từ mặt bo lên + jack ló khỏi mép bo). Chưa đổi số chung `brick-system.json` (ô 34 × 28 vẫn chứa bo 33 × 27) – đổi 1 lần khi có số jack.
  2. **Chữ IC bảo vệ U1** trên BMS (6 chân, cạnh R4): ảnh đọc được "262C…" không chắc → chụp lại thẳng, không lóa. 8205A × 6 là MOSFET, 2530 là mã lô.
  3. Mạch sạc CN3302: dòng sạc đặt bằng RCS (2 × R050) – Claude tra datasheet CN3302 để tính điện trở cho ≤ 1 A (TODO); mạch **không cân bằng cell**.
  4. ~~Mạch 5 V cho DevKit là loại nào~~ → **Tuan 2026-12-15: LM2596S (hàng đã về) + nút nhấn Ø12 đã về.** Hub v0.1 CHƯA có chỗ mạch 5 V →
     hub v0.2 thêm khay LM2596S. **Tuan đo 2026-12-15: bo 20 × 42** (→ `hub-params.json` mục `buck`). Tuan đo tiếp: cao cả tụ **9**, lỗ cách 2 mép **2**, ốc nút **14 × 2,3**.
     Lỗ tròn: tâm cách mép dài 2, mép ngắn ~7 Ø3,0 (Tuan đo lại 2026-12-15). Ảnh: **chỗ biến trở để trống** → có thể áp ra cố định, phải đo. Đo xong → bàn in thử nhỏ (lỗ nút + ốc + khay LM2596S) trước, đạt rồi mới in cả hub (~4 giờ, ~125 g).
     An toàn: chỉnh biến trở LM2596S ra **5,0 V đo bằng đồng hồ TRƯỚC khi nối DevKit** (hàng mới thường để áp khác); LM2596 cần vào cao hơn ra ~1,5–2 V (TODO datasheet) → pin 2S xuống 6,4 V vẫn còn sát mức.

- (2026-12-15) **Bàn in thử lắp linh kiện hub** `hub/print/plates-testing-hub-fit/print-testing-hub-fit.3mf` (53 ph, 22,7 g, 0,28 Extra Draft, 9 mẫu; dựng `hub/solidcraft/build_fit_test_hub.py`).
  In xong đặt linh kiện thật vào, báo **lọt / chặt / lỏng** từng mẫu: (1) `fit-rj45` mạch RJ45 lọt ô, jack lọt khe, 4 vít M2.5×6 giữ bo; (2) `fit-charger` CN3302 lọt, USB-C trùng miệng;
  (3) `fit-l9110` L9110S cắm 2 rãnh (28,4); (4) `fit-devkit` DevKit nằm ngửa trong viền; (5) `fit-cells` 2 cell trên gối (cell Ø17,3 lỏng là đúng – sẽ chèn xốp), BMS vào rãnh;
  (6) `fit-tongue-a/b` gờ vào rãnh; (7) `fit-buck` LM2596S trên 2 trụ, 2 vít M2.5×6 ăn chắc, không chạm đáy; (8) `fit-button` ren nút Ø12 lọt lỗ **1 khía (Ø12,0)** hay **2 khía (Ø12,2)**, ốc 14 xoay hết vòng không chạm gân.
  Kết quả → số chốt cho hub v0.2.
- (2026-12-14) **Bàn in thử khe Technic cấp 2** `level-2-essential/print/plates-testing-technic-fit/print-testing-technic-fit.3mf` (53 ph, 10,9 g): in xong báo
  (1) chốt cỡ mấy (1–3 chấm) bấm vào lỗ cỡ mấy (1–4 rãnh) **chặt vừa, rút ra được**, 2 thanh nối bằng chốt có lắc không; (2) trục cỡ mấy (khía) quay trơn trong lỗ tròn nào, cắm chặt vừa lỗ chữ thập nào;
  (3) bánh 12 + 20 trên 2 trục cách 2 lỗ có ăn khớp trơn không; (4) gạch 1×4 cắm núm có vừa, lỗ hông có tròn không. Chi tiết nhỏ đã bật brim.

- (2026-12-14) **Khối motor cấp 2 v0.1** (`level-2-essential/solidcraft/build_motor2_block.py`, gate PASS): Claude tự chọn để xe bài 7 chạy được –
  1. Khối **7×14 núm** (lớn hơn concept 8×4 ở bước 0): motor TT 70 mm + mạch RJ45 + 2 đầu ra chữ thập không lọt khối nhỏ hơn. Giữ hay thu nhỏ (bỏ 1 đầu ra → 6×14)?
  2. **Đĩa encoder chưa có chỗ** (cả 2 đầu trục dùng làm đầu ra). Cần encoder thì v0.2: đĩa trên đầu trục ngắn + cảm biến khe – Tuan chọn module quang trước.
  3. Mọi khối motor phải đấu dây giống nhau để lệnh "tiến" = 2 bánh cùng lăn về phía jack (TODO thử xe thật).

## Lịch sử sửa
- 2026-12-19: **cài mạng hub từ app** (Tuan chọn): giao thức mục 16 (`net_get/net_scan/net_set/name_set/net_cancel`, xác nhận bằng **nút Chọn trên hub** trong 30 s, ma trận hiện "?", không gửi lại mật khẩu) + `make_golden_net.py` 55 ca; firmware (pytest 262/262, build 1,08 MB, **chưa nạp mạch**); app v0.5 màn **Cài mạng hub** trong menu giáo viên (quét mạng, mật khẩu, đổi tên/màu, đếm ngược, Dùng địa chỉ này) – gate 255/255, ảnh `app-tablet/review/net-*.png`. TODO: thử trên hub thật; tra công thức dòng sạc CN3302 (datasheet chưa có, chip anh em 0,12 V/R_CS); đo 5 V LM2596S khi pin ~6,8 V + motor chạy (ngưỡng pin yếu 6,6 V có thể sát).
- 2026-12-19: **rà hướng dẫn lắp + đấu dây hub theo v0.2** (`hardware/hub-wiring.yaml` mục `assembly`, `hardware/WIRING.md` → `hardware/WIRING.pdf` 20 trang): L9110S sang khay phẳng 2 góc trước khay (bước H5), DevKit úp + Type-C + mỏ chặn/2 lẫy, loa sau trái, bỏ gyro; trụ Ø1,5 = vít nhọn tự tạo ren (RJ45, LM2596S, L9110S, sạc); **đổi thứ tự**: khay (L9110S, cổng A/B) trước, đóng nắp (3 vít từ dưới sàn tầng mạch) H7, pin H8 cuối; 5V DevKit qua Dupont để rút khi đo lần đầu. Gate thứ tự lắp 12 bước 104/104 dây PASS. **TODO cỡ × dài vít nhọn.**
- 2026-12-16 (chiều): **Tuan báo bàn thử vòng 2** – RJ45 đạt; ô sạc +1 (18), L9110S +1 (24, khay dời ±48,6), LM2596S 21 × 44 (trụ ±8,5; ±15); ESP32-D thêm mỏ chặn anten + 2 lẫy bấm đầu USB (`hub/solidcraft/hub_parts.py`, dùng chung hub + bàn thử).
  Gate hub checks-only 156/156; bàn thử vòng 3 PASS 28 ph 10,4 g (lớp 0,20).
- 2026-12-16: **hub v0.2 16×10 núm + đổi ESP32-D** (Tuan): ESP32-DevKitC V4 WROOM-32D úp, chân hướng lên; LM2596S góc trước phải; 2 L9110S khay phẳng góc trước khay; bỏ gyro;
  lỗ trụ vít **Ø1,5 vít nhọn tự tạo ren** cho RJ45/LM2596S/L9110S; mạch RJ45 quay về **34 × 28 gờ kê 3,0** (bản 33 × 27 / 2,5 nhét không vừa); sạc CN3302 gờ kê 3,0.
  Gate hub checks-only 150/150 PASS; bàn thử vòng 2 `print-testing-hub-fit.3mf` 36 ph 14,2 g PASS (vòng 1 đạt: khay cell, nút Ø12, gờ–rãnh → không in lại);
  cắt lớp hub đầy đủ 4 giờ 35 ph 140,0 g (khay WARN sàn bắc cầu z 2,4 như cũ, không tô support) – **chưa in, chờ bàn thử vòng 2**.
  Firmware sang ESP32 classic (`pins.h`, ADC, phân vùng 4 MB, sdkconfig) – pytest 216/216, build 1,05 MB, chưa nạp mạch.
  `brick-system.json` đổi `rj45_board` (34 × 28, gờ kê 3,0, `tap_d` 1,5) → **TODO chạy `run_all.py` dựng lại khối cấp 1/2 sau khi bàn thử vòng 2 đạt**.
- 2026-12-14 (tối): **firmware hub v0.4** (commit 8dc394a: 4 cổng, giao thức v4, ma trận, loa, nút – pytest 216/216 + build PASS, chưa nạp mạch) +
  **khối motor cấp 2 v0.1** (motor TT, trục 2 đầu → 2 đầu nối chữ thập lõm ở 2 hông; 2 khối giống hệt đặt cạnh nhau + hub úp ngang = xe 2 bánh thẳng hàng; bánh Technic Ø50) –
  gate 0 lỗi (va chạm motor/đầu nối/bánh bằng điểm mẫu), `level-2-essential/print/print-essential-motor2.yaml` (4 bàn 3 giờ 21 ph 87,6 g; thân WARN sàn bắc cầu z 2,4 như mọi khối – không cần tô support). Bài 5–8 sửa theo khối mới (quạt = trục 3 + bánh răng 36 + thanh 1×7;
  xe = 2 khối + hub + 4 tấm 2×4 chân trượt), bỏ "tấm đế 6×6 / chân gạch 2×4" sai chiều cao.
- 2026-12-14 (chiều): **app cấp 2 v0.1 + 9 bài học + đi dây** (Tuan: "làm app và bài học", "hướng dẫn đi dây từng bộ phận", phần mềm song song phần cứng):
  giao thức **v4 hub chung** (`protocol/PROTOCOL.md` mục 12–15, `make_golden_v4.py` 99 ca); app: màn chọn cấp (cấp 1 giữ nguyên) + cấp 2 bố cục B (soạn Hình/Chữ, Thiết bị, Bài học, Ma trận, mô phỏng hub) – gate 247/247, gz 97 KB;
  bài học `level-2-essential/lessons/lessons.json` (1 nguồn cho app + `LESSONS.md` in cho cô); sơ đồ dây hub 4 cổng + 4 khối `hardware/hub-wiring.yaml` + `hardware/WIRING.md` (Toolhub → Hướng dẫn).
  Còn: firmware hub v4 (4 cổng, ma trận, nút), ảnh lắp từng bài, thử kéo thả + nối hub thật trên máy tính bảng.
- 2026-12-14: **đồng bộ 1 hub cho cả 3 cấp** (Tuan): hub dời từ `level-2-essential/` ra `hub/` (`build_hub.py`, `hub-params.json`, `render_hub.py`, `print/print-hub.yaml` – cắt lớp lại 4 giờ 7 ph 124,7 g, khay WARN sàn bắc cầu như cũ); bộ não cấp 1 v0.1/v0.2 + bàn thử lắp bộ não + yaml bàn thử núm cũ + `.sc.bak` + concept hub A/B/C + `app-tablet/.delegate-tmp` → `backup/20261214-dong-bo-1-hub/` (264 file); `run_all.py` bỏ bộ não.
- 2026-12-14: **bộ Technic in 3D cấp 2 v0.1** (thanh, chốt bấm, trục chữ thập, bạc, bánh răng 12/20/36, gạch lỗ hông) – gate PASS; bàn thử khe 47 ph 9,7 g, bộ kit 2 bàn 3 giờ 52 ph 49,5 g (chờ bàn thử).
- 2026-12-12 (chiều): **số jack RJ45 thật** (thân 14,4, bo 33 × 27, gờ kê 3,0 → 2,5; khối cao hạ gờ kê riêng 1,0) + **trụ vít M2.5 giữ bo RJ45** trong `rj45_pocket` (Tuan: bản in thử board RJ45 đẹp nhưng thiếu ốc) → mọi khối + hub cấp 2; bàn in thử lắp bộ não `build_fit_test_brain.py` (7 mẫu, PASS 43 ph 17,8 g); `brick_lib` tự chia lô `trimesh.contains` 500 điểm (hết RAM ở motor/chạm/hub); gate khối motor 030 bỏ điểm nằm đúng mặt tì đáy hộp số (sâu 0,000, trước báo lẫn 11–27); `memjob.py` chừa ≥ 10 % RAM (Tuan: chỉ chạy 90 % RAM). Gate: 7 khối cấp 1 + hub cấp 2 PASS, cắt lớp không FAIL (WARN sàn bắc cầu z 2,4 như cũ).
- 2026-12-12: **bộ não cấp 1 v0.2 – số hàng thật** (Tuan đo): mạch sạc CN3302 35,6 × 17 × 4,1 (bỏ vành trước, gối cell giữa chặn), L9110S 28 × 22 × 14,2, cell Ø17,3 × 65,3 (ô giữ Ø18,4 + xốp 4 mm), dây hàn thay Dupont. Gate PASS 86 s (thêm `--checks-only`, kiểm va chạm giải tích thay `contains` ~5 ph); cắt lớp 3 bàn 3 giờ 10 ph 98,1 g (khay WARN sàn bắc cầu z 2,4 như cũ, không tô support).
- 2026-12-09: **hub cấp 2 v0.1** (gate PASS, 3 bàn 4 giờ 10 ph 126,3 g): ruột không vừa dáng C 12×8 → Tuan chọn giữ linh kiện, hub 2 tầng 111,8 × 79,8 × 60,8; 4 cổng = 2 sau + 2 hông; nút inox đồng bộ Ø12 – nguồn tự khóa (vách phải), Chạy/Chọn nhấn nhả, LED 3–6 V nối 5 V.
- 2026-12-09: Tuan duyệt bước 0 cấp 2 – hub C "Bậc thang", motor TT + đĩa encoder, app B "Hub ở giữa", Wi-Fi.
- 2026-12-06: **tách 3 cấp** (Tuan): `level-1-preschool/` (design, solidcraft, print, lessons), `level-2-essential/` (bước 0), `level-3-prime/`; phần dùng chung ở gốc.
  Cấp 1: **khối motor vàng TT v0.1** từ datasheet LC Dynamics MJ-22ZC. Cấp 2: bước 0 xong (3 dáng hub + motor encoder + 2 cảm biến; 3 bố cục app cấp 2 × 5 màn – `product-designer`).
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
