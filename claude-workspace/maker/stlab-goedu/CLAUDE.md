# STLab GoEdu – hệ gạch robot kiểu SPIKE (Tuan 2026-12-06)

Tách từ `../block-coding-car` (bản mẫu giáo 2026-12-02→12-06). Trạng thái, lộ trình cấp 0 / A / B, câu hỏi chờ: `README.md`.

## Đã chốt
- Hệ giống **LEGO Education SPIKE**, **3 cấp – 3 thư mục** (Tuan 2026-12-06): `level-1-preschool/` (cấp 1, 5 tuổi), `level-2-essential/` (cấp 2 "STLab SPIKE Essential", 6–10),
  `level-3-prime/` (cấp 3 "STLab SPIKE Prime", 10–14). Mỗi cấp có `design/ solidcraft/ print/ lessons/ README.md`; app-tablet, protocol, firmware, hardware, docs dùng chung ở gốc.
  Tên cũ: cấp 0 = cấp 1, cấp A = cấp 2, cấp B = cấp 3.
- Thiết kế STLab riêng – học cách dạy của LEGO Education, **không** chép tên/logo/chi tiết LEGO; không cần tương thích LEGO.
- Cổng khối: **RJ45 8P8C** (form-spec 3.0: 1-2 5 V, 3 ID, 4-5 GND, 6 SIG_A, 7-8 motor). Pin **không** đi qua RJ45.
- **Pin nằm trong hub** (bộ não) (Tuan 2026-12-06: như WeDo 2.0, cho gọn) – 2S1P 18650 + BMS JH-886108 + mạch sạc USB-C 2S. Không có khối pin riêng.
- **1 HUB CHUNG cho cả 3 cấp** (Tuan 2026-12-14: "đồng bộ 1 hub thôi"): thư mục `hub/` (CAD, bàn in, ảnh). Cấp chỉ khác **khối ngoại vi + bài học + chế độ app**.
  Bộ não riêng cấp 1 (v0.1/v0.2, 2 cổng) đã chuyển vào `backup/20261214-dong-bo-1-hub/` – **không dựng/in lại**. Hub chồng 2 tầng 16×10 núm (v0.2, Tuan 2026-12-16; v0.1 là 14×10): khay pin + tầng mạch + nắp.
- Hub = **ESP32-DevKitC V4 WROOM-32D** (ESP32 classic, flash 4 MB, không PSRAM; Tuan chốt 2026-12-16, đổi từ S3; chân gom ở `pins.h`; gyro I2C chưa gán chân) (ESP-IDF, firmware `firmware/brain/` – tên thư mục cũ, là firmware của hub; sơ đồ dây `hardware/brain-wiring.yaml` còn là bản 2 cổng, **TODO đổi sang hub 4 cổng**), app = web app cài như app trên iPad/Android, nói chuyện qua Wi-Fi.
- Mỗi cấp mới: **bước 0 giao diện** (dáng + mockup, duyệt ảnh) trước cơ khí.

## Gate
- App: `cd app-tablet && node --test "tests/*.test.mjs"` · Firmware: `cd firmware/brain && ..\.venv-host\Scripts\python.exe -m pytest -q tests` + `build.ps1`
  (`firmware/.venv-host` là junction tới `../block-coding-car/firmware/.venv-host`, không lên git).
- CAD cấp 1: `python level-1-preschool/solidcraft/run_all.py` (skill `stlab-brick-block`; `--fast` vòng sửa, `--hub` gộp hub, có cache dựng, đo vào `metrics/runs.jsonl`). Hub chung: `python hub/solidcraft/build_hub.py` (~2,5 ph, CAD ~50 s nhờ gộp boolean trong `brick_lib`; `--fast` = validation off; va chạm = `tools/print/scripts/collide.py` giao khối; khi sửa số chỉ chạy `--checks-only` + bàn thử, dựng đủ + cắt lớp hub khi bàn thử đạt) + `slice.py maker/stlab-goedu/hub/print/print-hub.yaml`. Technic cấp 2: `python level-2-essential/solidcraft/build_technic.py` (~15 s). Đổi giao thức → sửa `protocol/PROTOCOL.md` + `make_golden*.py` trước, chạy lại gate app + firmware **cả 2 dự án**.

## Bảng khe (cấp 1, dùng chung mọi cấp) – (**nguồn số: `level-1-preschool/solidcraft/brick-system.json`**, skill `stlab-brick-block`, 1 lệnh `run_all.py`)
| Mối ghép | Số | Nguồn |
|---|---|---|
| Núm gạch STLab | Ø5,10 cao 1,8 | fit-library `stlab/brick-stud` (in thật) |
| Ống đáy / gân váy | ống Ø6,50 trong 4,8; vách 1,2 + gân 0,7, mặt gân cách tâm núm 2,4; khe 0,1/bên | fit-library `stlab/brick-tube` (in thật) |
| Thân–nắp khối | gờ 1,0 × 1,5, rãnh +0,2 bề dày và đáy | skill mechanical-design – **TODO in thử** |
| Mạch RJ45 ra chân (bản ngang) | ô bo **34 × 28** + 0,2/bên, gờ kê **3,0** (= bản in thử đã khớp; bản 33 × 27 / 2,5 nhét không vừa – Tuan 2026-12-16), vành 1,2; khe jack = thân jack + 0,2 (15,3 × 14,4); **4 trụ Ø5 lỗ Ø1,5 vít nhọn tự tạo ren** (Tuan 2026-12-16) ở lỗ bo (±14,0; 6,3 / 16,5 từ mặt jack) | bản in thử đã khớp (trước 6556347) + ảnh (lỗ) – **TODO đo lỗ bo, rộng/sâu jack** |
| Vít M2.5×6 BHCS | xuyên Ø2,9, bậc đầu Ø5,2; tự ren Ø2,4 sâu 2,6 | fit-library ddw-kart + maker/CLAUDE.md (in thật) |
| LED KB003 | ô 6 + 0,4 | components.yaml bbox |
| Servo PG001/PG002 trong khối | tai trên 2 trụ, lỗ mồi Ø1,9 sâu 6; nắp cách tai 0,2; lỗ nắp = thân + 0,2/bên | STL chính hãng + skill mechanical-design – **TODO vít tai** |
| Hộp số 030 trong khối motor | thả từ trên, đế ngồi 0,2, ray 1,2 khe 0,2, nắp cách vỏ 0,2; khe trục vách Ø5,7 mở lên; mặt trục cách vách 0,1 | STL chính hãng + skill mechanical-design (vỏ đỡ trục Ø5,7) |
| Motor vàng TT trong khối (v0.1) | thả từ trên, đế nâng 2,96, ray 1,2 khe 0,2 (khoét quanh trục sau r + 0,9), đệm vách +Y 1,9 giữ mặt hộp số (kẹp motor rộng hơn 1,9/bên), nắp cách hộp số 0,2, khe trục vách Ø5,8 mở lên, đầu tai cách vách 0,5 | datasheet LC Dynamics MJ-22ZC (bản vẽ) – **TODO đo hàng thật** |
| Bánh trên trục TT | lỗ double-D Ø5,63 / vát 3,90 (trục 5,40/3,70 + dư như MEC-1), trục ăn 4,8 + vít M2 qua tâm (lỗ Ø2,2, bậc đầu Ø4,2 sâu 2,0) | suy từ fit-library mec1 – **TODO in thử, dài vít** |
| Mayơ bánh trên trục hộp số 030 | lỗ double-D ép Ø5,53 / vát 3,80, sâu 6,6 (trục ăn 5,5); cách vách 0,5 | fit-library `mec1/wheel-hub-double-d` (in thật) |
| Bánh in khối motor (v0.2) | Ø44 × 12, 2 rãnh chun rộng 3,0 sâu 1,5, gờ 2,0; trục cách đáy khối 14,4 → bánh ló dưới đáy 7,6 | Tuan chọn 2026-12-06 – **TODO thử chun thật** (v0.1 lốp LA027 trên thân Ø27,0) |
| Mạch RJ45 trong khối cao 9 tấm | gờ kê 5,2 (thay 2,5; jack cao hơn 1,0) | `rj45_pocket(under=)` |
| Khay ESP32-D (hub, Tuan 2026-12-16) | **ESP32-DevKitC V4 (WROOM-32D)** – **in thử vòng 3 ĐẠT** (Tuan 2026-12-16) – bo 29 × 55 (PCB 48,96 + anten 6,04), **úp** – module xuống đệm 1,0 → PCB cách sàn 4,1 (nút EN/BOOT 3,6 → khe 0,5); chân hướng lên 9: cắm Dupont cái (16,5 trên PCB) / hàn dây lên chân / không chân hàn vào lỗ; viền 1,2 cao 2 ngoài mép bo, khe 0,3; **cổng USB Type-C** (Tuan 2026-12-16; ổ 8,94 × 3,26) sát vách trái, cửa sổ vách theo đầu cắm dây ~12,4 × 6,5 + 0,3 (đáy cửa sổ thấp hơn sàn 1,1) – **TODO đo đầu cắm dây, cổng có giữa cạnh bo không, lồi ra mép PCB bao nhiêu (đang 1,0)**; **giữ bo** (vòng 3, Tuan 2026-12-16 "chưa có gì giữ"): mỏ chặn anten 0,9 + 2 lẫy bấm đầu USB y 6,25 / 22,75, tay 0,8 cách vách trái 0,5 (`hub_parts.devkit_hold`) – **TODO in thử** | bản vẽ Espressif `esp32_devkitc_v4_dimensions.pdf` (27,94 × 48,26 + 6,04, hàng chân cách 25,40) + Tuan đo 29 × 55 × 14 |
| L9110S (hub, Tuan 2026-12-16) | **khay phẳng** ô 29 × **22,5** (vòng 2: 23 → 24; **vòng 3 lỏng → 22,5**, khay ngoài 25,3; **vòng 4 ĐẠT**, Tuan 2026-12-16) + 0,2/bên, 4 gờ kê góc 4 × 4 cao 2,7 (chân hàn, Tuan 2026-12-16), 4 trụ Ø5 lỗ Ø1,5 vít nhọn, lỗ tính từ mép bo: theo ảnh `tools/parts-library/images/l9110s-2ch/20261216-top.jpg`: **cặp A ở đầu hàng chân** cách cạnh hàng chân 6; **cặp B ở đầu cục vít motor** cách cạnh cục vít 9,5; **cả 4 lỗ cách 2 cạnh dài 2,6**, thẳng hàng dọc (Tuan 2026-12-16; trước ghi 2,5 / 3,5 sai; 2 lần trước hiểu nhầm thành 2 cặp dọc cạnh dài) – **TODO tâm–tâm 2 hàng trên bo thật**, vành 1,2 hai cạnh dài, 2 đầu hở | Tuan đo 29 × 22 × 12 (không có bản vẽ hãng; shop 29 × 23,5 / 28 × 21, 4 lỗ Ø3) – Tuan đo + chốt 2026-12-16 |
| Nút XA008 trong khối chạm | PCB trên 2 trụ Ø6 cao 4,5 (đầu SH dưới PCB 3,1 → khe 1,4), vít M2.5×6 từ trên qua lỗ Ø2,7 vào tự ren Ø2,4; PCB cách vách sau 0,2 | STL chính hãng – **TODO in thử** |
| Mũ nút khối chạm | thân Ø20 trong lỗ nắp Ø20,4; gờ chặn Ø23 dày 2,9 dưới nắp, khe 0,2 khi nhả; nhô 2,0 trên nắp | skill mechanical-design – **TODO hành trình nút** |
| Khay pin (số bộ não cũ – **đưa vào hub v0.2**) | cell Ø18,4 + 0,4 trên 3 gối (đỉnh gối thấp hơn tâm 2,0), gờ chặn 1,2; BMS trong rãnh giữa 2 cell; đỉnh cell → sàn tầng mạch 3,2 = xốp 3 mm | datasheet Molicel ICR18650H (max) – giữ để thay cell chuẩn; cell đang có Ø17,3 × 65,3 (Tuan đo 2026-12-12) → xốp 4 mm |
| Khay ↔ tầng mạch | gờ khay 1,0 × 1,5 vào rãnh đáy tầng mạch +0,2 (như nắp); 4 vít M2.5×6 từ đáy khay vào sàn tầng mạch tự ren Ø2,4 | như thân–nắp – **TODO in thử** |
| Mạch sạc trong khay (CN3302) | bo 35,6 × 17 × 4,1 (USB-C lồi 1,7), **ô rộng 18** (Tuan 2026-12-16 vòng 2: +1) nằm dọc Y trên gờ kê **3,0** (Tuan 2026-12-16: +1 mm), 2 vành bên; **không vành trước**; **2 trụ Ø5 lỗ Ø1,5 vít nhọn** ở 2 lỗ ốc đầu BAT, cách cạnh BAT 2,2 + cạnh dài **2,7** trên bo 17 (Tuan 2026-12-16: vòng 4 in thử ĐẠT, dịch lỗ vào trong 0,5 – không in lại) – gối đỡ cell giữa chặn trước (khe 0,4), vách sau chặn sau; miệng USB-C 12,5 × 7 | Tuan đo 2026-12-12 |
| Đĩa xoay servo | lỗ côn miệng Ø5,00 sâu 0,49 → Ø4,64 ở sâu 2,70; vít Ø2,7 + bậc Ø5,0 | printables/servo-horn-sg90 (in thật) |
| Mạch 5 V LM2596S (chưa có chỗ trong v0.1) | bo 20 × 42 × cao 9 (cả tụ) → **ô 21 × 44** (Tuan 2026-12-16 vòng 2), 2 lỗ tròn chéo góc (ảnh `tools/parts-library/images/lm2596s-buck/`), trụ (±8,5; ±15) → **vòng 4 x ±7,5** (Tuan: vào giữa 1 mm theo chiều rộng; **in thử vòng 4 ĐẠT** 2026-12-16), Ø lỗ 3,0; trụ Ø6 cao 4, **lỗ trụ Ø1,5** vít nhọn tự tạo ren (Tuan 2026-12-16, bỏ Ø2,4) | Tuan đo 2026-12-15, `hub-params.json` `buck` |
| Hub chung **v0.2** (2 tầng **16×10** = 127,8 × 79,8, `hub/`, Tuan duyệt 2026-12-16) | khay: 2 cell giữa trước, 2 L9110S khay phẳng 2 góc trước, sạc CN3302 giữa sau (không vành trước), 2 cổng hông, khoang loa sau trái; vít khay (±24; 8) + (±16; 32). Tầng mạch: ESP32-D góc trước trái, LM2596S (17,5; −14,5) góc trước phải, 2 cổng sau, nút nguồn vách phải. Nắp: ma trận (44,5; −23,5), nút Chạy/Chọn (±53,5; 2,5). Bỏ khoang gyro | `hub/solidcraft/hub-params.json` – gate `build_hub.py` (`--checks-only` vài giây, 150 mục) |
| Nút kim loại Ø12 nhấn tạm (Chạy/Chọn) | lỗ nắp Ø12,0 (ren 11,8 + 0,2); chừa thân 15 × 15 × 22 dưới nắp (19,5 + uốn dây) | ảnh shop: ren Ø11,8 dài 11,5, mặt Ø14, thân 19,5; **ốc lục giác 14 (góc 16,17) × 2,3 – Tuan đo 2026-12-15** → hub v0.2 |
| Nút kim loại Ø12 tự khóa (nguồn hub) | lỗ vách phải Ø12,0; chừa thân Ø15 × 23 từ mặt trong vách, ốc Ø16 giữ chỗ | ảnh shop (cùng họ); ốc 14 × 2,3 (Tuan đo 2026-12-15) – **v0.1 giữ chỗ Ø16 < góc ốc 16,17 → v0.2 chừa Ø16,6** |
| Module L9110 trong hub v0.1 (cũ – v0.2 dùng khay phẳng) | PCB 30 × 20 cắm đứng trong rãnh 1,8 sâu 1,5, khe 0,2/bên; linh kiện 10,4 giữ chỗ | shop (30 × 20) – **Tuan đã đo L9110S 28 × 22 × 14,2 (2026-12-12) → hub v0.2 dùng số đo** |
| Technic in 3D cấp 2 – lỗ tròn | Ø4,92 xuyên + bậc Ø6,1 sâu 0,9 hai mặt; thanh dày/rộng 7,8, bước 8 | fit-library `ddw-kart/technic-pin-printed` (PLA) – **TODO bàn thử PETG** |
| Chốt bấm Technic | in nằm Ø4,6 vát 2 mặt 3,8, gờ giữa Ø5,6 × 1,5, ngạnh Ø5,84 ở 7,02–7,15 + côn dẫn, khe xẻ 2,6 từ 1,6, dài 15,7 | như trên; vị trí ngạnh STLab tự đặt – **TODO bàn thử** |
| Trục chữ thập / lỗ chữ thập | trục Ø4,6 cạnh 1,8 (in nằm); lỗ 4,8 × 2,0 (+0,2) | STLab đặt (chưa có mẫu cộng đồng) – **TODO bàn thử 4 cỡ** |
| Bánh răng | module 1, góc áp 20°, khe răng 0,2 tổng, dày 3,8; 12/20/36 răng | STLab đặt – **TODO bàn thử 12 + 20** |
| Khối motor cấp 2 (TT, `level-2-essential/solidcraft/build_motor2_block.py`) | 7×14 núm × 10 tấm; hộp số lệch x −0,3 → 2 đầu trục ±18,3; **đầu nối** Ø11 dài 17,6: double-D 5,63/3,90 sâu 8,6 (trục ăn 8,3) + sàn 0,4 + chữ thập 4,8×2,0 sâu 8,6; cổ Ø8 qua khe vách Ø8,4 mở lên, vai tựa mặt trong vách khe 0,2, mặt ngoài lõm 0,3 | như khối TT cấp 1 – **TODO in thử ép double-D** |
| Bánh xe Technic Ø50 | lỗ chữ thập xuyên, dày 12, 2 rãnh chun; trục 3 (ăn 8,6 trong đầu nối) + bạc; ló dưới đáy khối 7,6 → chân trượt 2 tấm (6,4) | STLab đặt – **TODO thử chun** |
Không cần tương thích LEGO (Tuan 2026-12-04). Jack RJ45 8P8C cắm ngang không biến áp, **trên mạch ra chân bán sẵn bản ngang** (Tuan 2026-12-04, bỏ hàn chân jack trần); đổi chân cắm → sửa form-spec mục 3.0.
