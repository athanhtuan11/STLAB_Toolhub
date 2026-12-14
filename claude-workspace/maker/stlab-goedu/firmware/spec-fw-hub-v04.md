# Spec – firmware HUB chung v0.4 (giao thức v4) – Claude 2026-12-14

Tuan 2026-12-14: 1 hub cho mọi cấp; đồng ý làm firmware hub khi linh kiện chưa về → **chỉ build + test trên máy, KHÔNG nạp mạch**.
Người làm: `coder`. Không đổi giao thức/số liệu; mơ hồ → chọn cách đơn giản nhất, ghi `TODO`, báo lại.

## Nguồn
- Firmware hiện có (bộ não 2 cổng, v2/v3): `firmware/brain/` (ESP-IDF 5.5.4, ESP32-S3) + `firmware/spec-fw-brain-v01.md` + `firmware/brain/README.md`. **Sửa tại chỗ** (giữ tên thư mục `brain/`; tên firmware/hostname đổi sang `hub-<màu>`).
- Chân: `hardware/hub-wiring.yaml` (nguồn duy nhất; bảng GPIO tóm tắt ở `hardware/WIRING.md` mục 2). Bỏ chân EN cổng của bản cũ (thay PTC).
- Giao thức: `protocol/PROTOCOL.md` mục 6–15; tham chiếu `protocol/make_golden_v4.py` + `golden-v4.json` (99 ca), `golden-v2.json`, `golden-v3.json`.
- App nhúng: `app-tablet/dist` (đã có cấp 2; build lại bằng `python app-tablet/build.py` trước khi build firmware).

## Việc
1. `pins.h` theo hub-wiring.yaml: 4 cổng (ID ADC1 1/2/6/7, SIG 4/5/15/16, motor 39/40, 41/42, 17/18, 21/47), ma trận DIN 13, nút Chạy 14, nút Chọn 12,
   loa PWM 11, I2C 8/9 (gyro chưa chọn: chỉ khai báo, không driver), đo pin ADC 10.
2. Nhận dạng khối 4 cổng (ID ADC, bảng điện trở form-spec 3.0); motor chỉ có PWM khi ID = motor (L9110 IN để LOW khi khác).
3. Thông dịch **v4** (mục 13–15): validate y hệt golden-v4 (cùng mã lỗi, cùng thứ tự), chạy cây: motor_on (secs 0 = không chờ), motor_off, drive (A trái, B phải),
   servo, light, matrix (25 LED WS2812, 1 màu, **độ sáng ≤ 20 %** – giới hạn dòng 5 V), matrix_off, sound (LEDC, gam Đô trưởng C4–C6), wait, repeat (0 = mãi, ≥ 10 ms/vòng),
   wait_touch, wait_btn, chuỗi `on` when_btn/when_touch (bận thì bỏ qua, gửi event run:false), armed 5 phút → stopped idle, `step`/`done`/`stopped`/`err port_mismatch`
   theo `mismatches4`. Vẫn nhận **v2, v3** như cũ (cấp 1 chạy trên hub).
4. Nút Chạy: rảnh → chạy lại chương trình nạp gần nhất (RAM); đang chạy → Dừng. Nút Chọn → sự kiện `btn sel`. Chống dội 30 ms (`TODO` theo nút thật).
5. `hello`: `kind:"hub"`, `proto:[2,3,4]`, `hub:{matrix,sound,buttons:["run","sel"],imu:false}`, `ports` 4 cổng, `batt_mv`. Pin yếu (< 6 400 mV, `TODO`) → dừng + ma trận báo.
6. Bỏ thứ cũ không còn: nút Dừng riêng GPIO14 cũ (nay là nút Chạy), chân EN cổng.

## Gate (viết test trước; build chạy thật, không tin .bin cũ)
- `cd firmware/brain && ..\.venv-host\Scripts\python.exe -m pytest -q tests` – mọi test PASS. Được sửa `tests/test_static_fw.py` cho đọc `hardware/hub-wiring.yaml`
  thay `brain-wiring.yaml` (cùng kiểu kiểm: mọi GPIO trong yaml có trong pins.h và ngược lại, không chân cấm 0/3/19/20/26–37/43–46/48).
  Thêm test: **từng ca golden-v4** cho validate + expand của bản C (dịch host như test golden v2/v3 đang làm), mismatches4, mô phỏng thời gian chạy ≥ 10 ca
  (motor secs 0, wait_touch, when_btn bận/rảnh, Dừng, repeat mãi mãi + giới hạn 10 ms), nhận dạng ID 4 cổng (ngưỡng ADC).
- `build.ps1` PASS (ghi cỡ .bin, % phân vùng app). Golden v2/v3 vẫn PASS.
- `firmware/brain/README.md` + `firmware/spec-fw-brain-v01.md` ghi đây là firmware hub (thêm mục v0.4). Không commit/push. Không nạp mạch, không chạy release OTA.
- Báo lại ≤ 25 dòng: test PASS/tổng, cỡ bin, file sửa, TODO, chỗ giao thức mơ hồ.
