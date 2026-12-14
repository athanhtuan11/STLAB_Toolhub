# Spec – firmware bộ não v0.1 (ESP-IDF 5.5.4, ESP32-S3-DevKitC-1 N16R8) – Claude 2026-12-04

Thư mục: `firmware/brain/` (dự án ESP-IDF riêng, tên `block_coding_brain`). **Mẫu: `firmware/car/`** – chép cấu trúc
(`build.ps1`, `CMakeLists.txt`, `sdkconfig.defaults`, `partitions.csv`, `idf_component.yml`, `netcfg.c`, `ota.py`, `wifi-setup.py`,
`tests/` với zig + cJSON) rồi sửa. **Không sửa `firmware/car/`, `protocol/`, `app-tablet/`.** Chưa có phần cứng: KHÔNG nạp mạch.

## Nguồn sự thật
- `protocol/PROTOCOL.md` mục 6–9 (v2) + mục 10–11 (v3 sự kiện chạm, đề xuất). Ca kiểm: `protocol/golden-v2.json`, `protocol/golden-v3.json`.
- Chân: bảng dưới (Claude chọn theo datasheet DevKitC-1: tránh strapping 0/3/45/46, USB 19/20, flash 26–32, PSRAM octal 33–37, UART0 43/44).
  Ghi y hệt vào `pins.h` và `hardware/brain-wiring.yaml` (bản gốc do Claude viết sẵn – coder chỉ đọc, không đổi số).

| Chức năng | GPIO |
|---|---|
| Cổng A: ID (ADC1) / SIG_A / nguồn 5 V cổng EN | 1 / 4 / 11 |
| Cổng B: ID / SIG_A / EN | 2 / 5 / 12 |
| Cổng C, D (dự phòng, `PORT_COUNT` = 2 mặc định, để 4 được): ID 8, 9 · SIG_A 6, 7 · EN 13, 21 |
| L9110S kênh 1 (motor cổng A) IA / IB | 39 / 40 |
| L9110S kênh 2 (motor cổng B) IA / IB | 41 / 42 |
| Pin (chia áp, ADC1) | 10 |
| Nút Dừng (kéo lên nội, mức thấp = nhấn) | 14 |
| LED RGB trên bo (WS2812) | 38 (`TODO` DevKitC-1 v1.0 là 48) |

## Chức năng
1. **Thông dịch** `main/prog.c` + `prog.h`: hàm C thuần (không phụ thuộc ESP-IDF khi `PROG_HOST_TEST=1`):
   `prog_parse_v2(cJSON*, ...)` và `prog_parse_v3(...)` theo đúng thứ tự kiểm + mã lỗi PROTOCOL; `prog_duration_ms(step)` = bảng mục 8;
   bộ nhận `run` chọn theo `v` (2 hoặc 3, khác → `bad_version`).
2. **Test host** `tests/run_golden.c` + `tests/test_golden_fw.py` (zig cc như xe): chạy MỌI ca golden-v2 (steps + ms + mã lỗi) và golden-v3
   (main, on theo cổng, ms, mã lỗi). `tests/test_static_fw.py`: kiểm `pins.h` đúng bảng trên, không dùng GPIO cấm, có nhả motor khi dừng,
   có giới hạn duty, có `TODO` ở ngưỡng ID/duty/pin, không có khối hàm rỗng.
3. **Cổng** `ports.c`: đọc ID mỗi 200 ms (trung bình 8 mẫu, ADC hiệu chỉnh), phân loại theo bảng mV (pull-up 10 kΩ lên 3,3 V trong bộ não,
   điện trở ID xuống GND trong khối – **đề xuất, `TODO` đo**): servo 1 kΩ ≈ 300 mV · button 2,2 kΩ ≈ 595 · light 4,7 kΩ ≈ 1055 · motor 10 kΩ ≈ 1650 ·
   hở ≈ 3300 → `none`; ngưỡng = trung điểm giữa 2 mức kề. Đổi loại ổn định 2 lần đọc liên tiếp → gửi `ports` tới mọi client.
   Nguồn 5 V cổng (EN) chỉ bật khi dev ≠ none; **chân motor (L9110S) chỉ có điện khi cổng đọc được `motor`** (form-spec 3.3).
4. **Cơ cấu**: servo LEDC 50 Hz 500–2500 µs (vẫy 90° → 150° → 30° → 90° trong 1 s/lần); motor L9110S PWM 20 kHz trên IA (IB = 0) chiều thuận,
   **duty tối đa `MOTOR_DUTY_MAX` = 60 %** (pin 7,4 V – `TODO` theo điện áp định mức motor vàng/030), dốc tăng 200 ms; `fwd/back/left/right`
   dùng kênh 1 (bánh trái, cổng A) + kênh 2 (bánh phải, cổng B) như mục 7; đèn WS2812 trên SIG_A qua RMT (`led_strip`), độ sáng ≤ 25 %;
   nút cảm biến: SIG_A input kéo lên, chống dội 30 ms, sườn nhấn → `event` (mục 11).
5. **Chạy**: task riêng, `step` khi bắt đầu mỗi bước; `done`; v3 armed + `event` + chuỗi chạm, bỏ qua chạm khi đang chạy, hết 5 phút → `stopped why:"idle"`.
   Dừng (`stop`, nút GPIO14, pin yếu): motor IA=IB=0 trong ≤ 50 ms, servo giữ góc, đèn tắt.
6. **Mạng** (chép từ xe): STA từ NVS / AP `brain-<màu>` sau 20 s, mDNS `<name>.local` (mặc định `bo-nao-xanh`), HTTP `/` phục vụ
   `app-tablet/dist/index.html` nén gzip (build.ps1 tạo `main/www/index.html.gz` từ `app-tablet/dist/`; thiếu → placeholder + WARN),
   `/ws` WebSocket (hello `kind:"brain"`, `proto:[2,3]`, `ports`, `batt_mv`, `busy`; run/stop/dry; `batt` mỗi 5 s), `/info`, `POST /ota` khóa
   `X-OTA-Key` (lấy từ NVS/biến build như xe – **không ghi khóa vào mã**), rollback bật.
7. Pin: chia áp 1/3 (7,4 V pin 2S → ≤ 2,8 V ADC – `TODO` điện trở), ngưỡng từ chối `run` 6600 mV, dừng khi < 6400 mV liên tục 2 s (`TODO`).

## Gate (phải PASS trước khi báo xong)
- `cd firmware/brain; ..\.venv-host\Scripts\python.exe -m pytest -q tests` → toàn bộ PASS (golden v2 + v3 + static).
- `powershell -File firmware/brain/build.ps1` build THẬT ra `build/block_coding_brain.bin` mới (xóa .bin/.elf cũ trước), in kích thước.
- Gate xe cũ vẫn PASS: `cd firmware/car; ..\.venv-host\Scripts\python.exe -m pytest -q tests`.
- `.gitignore` cho `build/`, `.host-build/`, `managed_components/`, `sdkconfig.old`, log.

---

# Mục v0.4 – đây là firmware của HUB chung (Claude 2026-12-14, spec: `spec-fw-hub-v04.md`)
Firmware này (thư mục `brain/`) **không còn là bộ não 2 cổng cấp 1** mà là firmware HUB chung 4 cổng; phần trên là lịch sử v0.1. Khác biệt:
- Chân theo `hardware/hub-wiring.yaml` (bảng ở `brain/README.md`): 4 cổng, 4 kênh motor (2 × L9110S), ma trận 13, nút Chạy 14 / Chọn 12, loa 11, I2C 8/9, đo pin 10.
  Bỏ chân EN cổng và nút Dừng riêng. Mỗi cổng dùng đúng 1 kênh LEDC (servo hoặc motor), loa 1 kênh (≤ 8 kênh).
- Thông dịch **v4** (PROTOCOL mục 12–15): `main/prog4.c` (kiểm + chuẩn hóa + bung + mismatches4, golden-v4 99 ca) + `main/run4.c` (cây, `repeat` mãi ≥ 10 ms/vòng,
  `wait_touch`/`wait_btn`, sự kiện `when_btn`/`when_touch`, bận thì bỏ qua + `event run:false`, armed 5 phút → `stopped idle`). Vẫn nhận v2, v3.
- `hello`: `kind:"hub"`, `proto:[2,3,4]`, `hub:{matrix,sound,buttons:["run","sel"],imu:false}`. Nút Chạy: rảnh = chạy lại chương trình gần nhất, đang chạy = Dừng.
  Nút Chọn → `event btn sel`. Pin yếu → dừng + ma trận hiện dấu chấm than.
- Gate: `pytest -q tests` (golden v2 + v3 + v4, mô phỏng thời gian chạy bằng đồng hồ ảo, nhận dạng ID 4 cổng, static) + `build.ps1`. KHÔNG nạp mạch.
