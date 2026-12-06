# block-coding-car – xe ESP32-S3 lập trình kéo thả kiểu ScratchJr cho bé lớp 1

Tuan bắt đầu 2026-11-16. Bé (lớp 1, 6–7 tuổi) kéo thả khối lệnh bằng hình trên máy tính → bấm Chạy → **xe thật** chạy trên thảm ô.
Thiết kế mới của STLab – tham khảo cách học của ScratchJr (khối icon ngang), KHÔNG chép giao diện/nhân vật/icon của ScratchJr.
Kế hoạch đã duyệt: `C:\Users\hoang\.claude\plans\l-n-d-n-robotics-fizzy-pearl.md` (tóm tắt ở README).

## Đã chốt (2026-11-16)
- Bo **ESP32-S3 N16R8 DevKit**; **2 × 28BYJ-48 5 V + ULN2003**; pin **4 × AA NiMH** hộp khóa vít (không Li-ion).
- Kết nối **Wi-Fi lab**, xe tự phục vụ app web (`robot-<màu>.local`, websocket `/ws`), không cài phần mềm.
- Dùng chung thông số thân xe/thảm ô 150 mm với `maker/card-coding-robot/` (Cú con – tạm dừng).
- Firmware ESP-IDF (chuẩn repo). App HTML/JS thuần nhúng flash. Chương trình = JSON danh sách khối, xe thông dịch.

## Bước 0 – Giao diện – `design/` (làm TRƯỚC)
- `brief.md` → 3 dáng xe (`concepts/`) + 3 bố cục app (`ui-mockups/`) + `cmf.png` → `contact-sheet.png` → Tuan chọn bằng ảnh.
- Chưa chọn thì chưa làm cơ khí/firmware/app thật.

## Cấu trúc
`design/` · `app/` (web kéo thả + mô phỏng) · `firmware/` (ESP-IDF) · `hardware/` (wiring.yaml, BOM) · `solidcraft/` · `print/` · `lessons/` · `docs/`.

## An toàn
- Trẻ 6–7: không chi tiết rời nhỏ, vít không lộ, bánh giấu, hộp pin mở bằng tua vít, NiMH. Firmware nhả cuộn stepper khi đứng yên.
- Nguồn: LDO DevKitC-1 v1.1 (SGM2212) tối đa 5,5 V, chân 5V nối thẳng LDO → **bắt buộc buck-boost 5 V**, không cấp pin thẳng. Không cắm USB khi pin bật (`hardware/BOM.md`).

## Trạng thái
- 2026-11-16: bước 0 xong – Tuan chọn **dáng A Xe hộp mặt cười + app U1**, bộ khối rút gọn, nút Dừng luôn đỏ. Giai đoạn 1 xong (giấy): `hardware/BOM.md`, `hardware/wiring.yaml` (render Toolhub OK), parts-library + 28BYJ-48/ULN2003. Tiếp: Tuan mua linh kiện; giai đoạn 2 firmware + 3 app làm song song được.
- 2026-11-16: GĐ2 firmware v0.1 + GĐ3 app v0.1 PASS (chưa thử mạch). **Đổi ngữ nghĩa khối → sửa `protocol/PROTOCOL.md` + `make_golden.py` trước**, rồi chạy lại 2 gate: `firmware/car`: `..\.venv-host\Scripts\python.exe -m pytest -q tests` + `build.ps1`; `app`: `node --test "tests/*.test.mjs"`. Tiếp: Tuan duyệt ảnh app, mua linh kiện → nạp USB lần đầu, hiệu chỉnh `cal`; GĐ4 CAD.
- 2026-11-16: GĐ4 CAD v1 PASS – `solidcraft/build_car.py` + `params.json` (nguồn số), gate `solidcraft/tests/test_build.py` (`--no-slice` khi lặp). Đổi hình học bánh/vết → tính lại `steps_90` trong PROTOCOL + firmware. Chờ Tuan in thử bàn p1–p6 + đo hàng thật (hộp 4×AA, MX, O-ring, loa, ULN2003).

## Bản mẫu giáo (2026-12-02→) – bảng khe (**nguồn số: `solidcraft/preschool/brick-system.json`**, skill `stlab-brick-block`, 1 lệnh `run_all.py`)
| Mối ghép | Số | Nguồn |
|---|---|---|
| Núm gạch STLab | Ø5,10 cao 1,8 | fit-library `stlab/brick-stud` (in thật) |
| Ống đáy / gân váy | ống Ø6,50 trong 4,8; vách 1,2 + gân 0,7, mặt gân cách tâm núm 2,4; khe 0,1/bên | fit-library `stlab/brick-tube` (in thật) |
| Thân–nắp khối | gờ 1,0 × 1,5, rãnh +0,2 bề dày và đáy | skill mechanical-design – **TODO in thử** |
| Mạch RJ45 ra chân (bản ngang) | ô bo 34 × 28 + 0,2/bên, gờ kê 3 (mối hàn dưới bo), vành 1,2; khe jack = thân jack + 0,2 (nháp 15,3 × 13,4) | robotbit.vn (bản dọc 34 × 28) + KiCad 54602 – **TODO đo hàng thật** |
| Vít M2.5×6 BHCS | xuyên Ø2,9, bậc đầu Ø5,2; tự ren Ø2,4 sâu 2,6 | fit-library ddw-kart + maker/CLAUDE.md (in thật) |
| LED KB003 | ô 6 + 0,4 | components.yaml bbox |
| Servo PG001/PG002 trong khối | tai trên 2 trụ, lỗ mồi Ø1,9 sâu 6; nắp cách tai 0,2; lỗ nắp = thân + 0,2/bên | STL chính hãng + skill mechanical-design – **TODO vít tai** |
| Hộp số 030 trong khối motor | thả từ trên, đế ngồi 0,2, ray 1,2 khe 0,2, nắp cách vỏ 0,2; khe trục vách Ø5,7 mở lên; mặt trục cách vách 0,1 | STL chính hãng + skill mechanical-design (vỏ đỡ trục Ø5,7) |
| Mayơ bánh trên trục hộp số 030 | lỗ double-D ép Ø5,53 / vát 3,80, sâu 6,6 (trục ăn 5,5); cách vách 0,5 | fit-library `mec1/wheel-hub-double-d` (in thật) |
| Bánh in khối motor (v0.2) | Ø44 × 12, 2 rãnh chun rộng 3,0 sâu 1,5, gờ 2,0; trục cách đáy khối 14,4 → bánh ló dưới đáy 7,6 | Tuan chọn 2026-12-06 – **TODO thử chun thật** (v0.1 lốp LA027 trên thân Ø27,0) |
| Mạch RJ45 trong khối cao 9 tấm | gờ kê 6,2 (thay 3,0) → khe trên jack 1,2 | `rj45_pocket(under=)` |
| Bộ não ESP32-S3 | DevKitC-1 nằm ngửa trên khay: viền 1,2 cao 2 quanh PCB, khe 0,3, tì lên vỏ module + đệm in 0,4; L9110S cắm rãnh 1,8 sâu 1,5 | STEP DevKitC-1 chính hãng + shop L9110S – **TODO đo L9110S, Dupont** |
| Nút XA008 trong khối chạm | PCB trên 2 trụ Ø6 cao 4,5 (đầu SH dưới PCB 3,1 → khe 1,4), vít M2.5×6 từ trên qua lỗ Ø2,7 vào tự ren Ø2,4; PCB cách vách sau 0,2 | STL chính hãng – **TODO in thử** |
| Mũ nút khối chạm | thân Ø20 trong lỗ nắp Ø20,4; gờ chặn Ø23 dày 2,9 dưới nắp, khe 0,2 khi nhả; nhô 2,0 trên nắp | skill mechanical-design – **TODO hành trình nút** |
| Đĩa xoay servo | lỗ côn miệng Ø5,00 sâu 0,49 → Ø4,64 ở sâu 2,70; vít Ø2,7 + bậc Ø5,0 | printables/servo-horn-sg90 (in thật) |
Không cần tương thích LEGO (Tuan 2026-12-04). Jack RJ45 8P8C cắm ngang không biến áp, **trên mạch ra chân bán sẵn bản ngang** (Tuan 2026-12-04, bỏ hàn chân jack trần); đổi chân cắm → sửa form-spec mục 3.0.
