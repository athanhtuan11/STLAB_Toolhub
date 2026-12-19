# Firmware HUB chung v0.4 (thư mục `brain/`, project `block_coding_brain`)

**Đây là firmware của HUB chung 4 cổng** (Tuan 2026-12-14: 1 hub cho cả 3 cấp); tên thư mục `brain/` giữ để khỏi vỡ đường dẫn, tên máy mặc định
`hub-xanh` (mDNS `<tên>.local`, AP `hub-<màu>`). ESP32-DevKitC V4 38 chân (WROOM-32D: ESP32 classic, flash 4 MB, không PSRAM; chuyển từ S3 2026-12-16) + 2 × L9110S (4 kênh motor) + 4 cổng RJ45 A–D + ma trận 5×5 WS2812
+ loa PWM + nút Chạy / Chọn. Nhận chương trình **v2, v3, v4** qua WebSocket `/ws`. Giao thức: `../../protocol/PROTOCOL.md` mục 4, 6–15
(nguồn duy nhất). Chân: `../../hardware/hub-wiring.yaml`. Spec: `../spec-fw-brain-v01.md` (mục v0.4) + `../spec-fw-hub-v04.md`.
**Chưa thử trên mạch thật** – chưa nạp lần nào (v0.4 chỉ build + test trên máy).

## An toàn
- Pin 2S 7,4 V qua buck 5 V vào chân 5V của DevKit; **không** cấp pin thẳng vào 5V. Không cắm USB khi công tắc pin bật.
- Motor: PWM 20 kHz, duty tối đa `MOTOR_DUTY_MAX` = 60 % (tốc độ 100 % của khối = 60 % duty), dốc tăng; 8 chân IN của L9110S luôn LOW lúc lên điện và chỉ có PWM khi ID cổng = `motor`.
- Ma trận 25 LED: độ sáng ≤ 20 % (`MATRIX_MAX_PCT`, giới hạn dòng 5 V). Đèn khối + LED bo ≤ 25 %.
- Dừng (`stop`, **nút Chạy GPIO15 khi đang chạy**, pin < 6400 mV liên tục 2 s, hết 5 phút chờ sự kiện): IA = IB = 0 trong ≤ 50 ms, servo giữ góc, đèn + ma trận + loa tắt. Nút Chạy khi rảnh = chạy lại chương trình nạp gần nhất (RAM, mất khi tắt nguồn). Pin < 6600 mV khi rảnh: ma trận hiện dấu chấm than, `run` bị từ chối.
- Khóa OTA và mật khẩu Wi-Fi nằm trong NVS (lệnh UART0 `WIFI`, `OTAKEY`, `NAME` như xe), không ghi vào mã/log.

## Build + test
```
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1      # -> build\block_coding_brain.bin
..\.venv-host\Scripts\python.exe -m pytest -q tests                # golden v2 + v3 + v4 + mô phỏng chạy + static
```
`build.ps1` chép `../../app-tablet/dist/index.html.gz` vào `main/www/` (thiếu thì dùng `main/placeholder.html` + WARN; không chạy
`app-tablet/build.py`; chạy `python app-tablet/build.py` trước khi build). OTA: `ota.py` (khóa từ biến môi trường `STLAB_BRAIN_OTA_KEY`); cài Wi-Fi/tên: `wifi-setup.py`.
Mạng: STA từ NVS, 20 s không nối được → AP `hub-<màu>`; mDNS `<tên>.local` (mặc định `hub-xanh`; máy cũ giữ tên đã lưu trong NVS).

## Chân GPIO (`main/pins.h`, khớp `../../hardware/hub-wiring.yaml`; test 2 chiều)
| Chức năng | GPIO |
|---|---|
| Cổng A / B / C / D: ID (ADC1, chỉ-vào, R kéo lên 10 kΩ ngoài) | 36 / 39 / 34 / 35 |
| Cổng A / B / C / D: SIG_A | 25 / 26 / 27 / 33 |
| L9110S #1: A (cổng A) IA·IB · B (cổng B) IA·IB | 4·16 · 17·18 |
| L9110S #2: A (cổng C) IA·IB · B (cổng D) IA·IB | 19·21 · 22·23 |
| Ma trận DIN · nút Chạy · nút Chọn (= BOOT) · loa PWM | 13 · 15 · 0 · 14 |
| I2C gyro SDA·SCL (**chưa gán**, `-1`, chưa có driver) · đo pin (ADC1) · đèn nút (NPN) | – · 32 · 2 |
Chân trống: 5, 12 (12 không được kéo lên lúc khởi động). Cấm: 1/3 (UART log), 6–11 (flash). Kênh ADC lấy qua `adc_oneshot_io_to_channel()` (adc.c), hiệu chuẩn line fitting trên ESP32.
**Đổi chip** = sửa `pins.h` + `$Chip` ở đầu `build.ps1` + `sdkconfig.defaults`/`partitions.csv` + `hub-wiring.yaml`.
Bỏ: chân EN 5 V từng cổng (thay PTC trên mạch), nút Dừng riêng (GPIO15 nay là nút Chạy).

## Cài mạng hub từ app (PROTOCOL mục 16)
Lệnh WS mới: `net_get` (trả `net`), `net_scan` (quét không chặn → `net_scan` gửi mọi client, tối đa 12 mạng), `net_set {ssid,pass}`, `name_set {name,color}`, `net_cancel`.
`net_set`/`name_set` hợp lệ → chờ xác nhận 30 s: gửi `confirm`, ma trận hiện dấu `?` (màu 3), đèn nút nháy 6 Hz; **nút Chọn = xác nhận**
(lưu NVS → `net_ok` → nối STA mới / khởi động lại sau 1 s nếu đổi tên), **nút Chạy** hoặc `net_cancel` → `err confirm_cancel`, hết giờ → `err confirm_timeout`.
Lỗi: `bad_net`, `bad_name`, `busy` (đang chạy chương trình hoặc đang chờ xác nhận). Mật khẩu không log, không gửi lại, xóa buffer sau khi lưu.
Hub gửi `net` cho mọi client khi STA có IP hoặc mất kết nối. Kiểm hợp lệ: `main/netval.c` (C thuần, test host `tests/test_netval_fw.py` theo `golden-net.json`).

## Cấu trúc
`main/prog.c` v2/v3 (C thuần, test host) · `prog4.c` v4: kiểm + chuẩn hóa + bung + `mismatches4` (C thuần, golden-v4) · `run4.c` thông dịch cây v4 +
bộ quyết định sự kiện/nút (C thuần, phần cứng qua `p4_hal_t`, test bằng đồng hồ ảo `tests/run_sim4.c`) · `portid.h` ngưỡng ID · `ports.c` đọc ID + chống dội nút chạm ·
`act.c` servo/motor/đèn (mỗi cổng đúng 1 kênh LEDC: servo trên SIG hoặc motor trên IA/IB; 4 + 1 kênh loa ≤ 8 kênh LEDC) · `matrix.c` 5×5 ·
`sound.c` loa (LEDC timer 2, gam Đô C4–C6) · `adc.c` · `batt.c` · `led.c` LED bo · `netcfg.c` Wi-Fi/mDNS/UART/quét mạng · `netval.c` kiểm SSID/mật khẩu/tên/màu (C thuần) · `main.c` WebSocket, runner, nút, OTA.

## TODO còn mở (cần mạch thật / chốt phần cứng)
- Điện trở ID thật (servo 1 k, nút 2,2 k, đèn 4,7 k, motor 10 k) → ngưỡng mV trong `ports.c`; pull-up 10 kΩ.
- Điện trở chia áp pin (`DIVIDER` 3 trong `batt.c`) và ngưỡng 6600 / 6400 mV; duty motor 60 % theo điện áp định mức motor vàng/030.
- Chiều quay motor (`MOTOR1_POLARITY`, `MOTOR2_POLARITY` trong `act.c`; cổng C/D = +1).
- Số LED khối đèn (hiện 1); **ESP32 có 8 kênh RMT TX** (S3 chỉ 4): ma trận 1 + 4 khối đèn = 5, đủ; mức nhấn nút (hiện thấp).
- Loa: biên độ 50 % duty chưa hạ (bảo vệ tai trẻ), chọn mạch khuếch đại; gyro I2C chưa chọn (`hub.imu:false`).
- Nút Chạy/Chọn chống dội 30 ms theo nút thật; `done` của chuỗi `when_btn` gửi `chain:"sel"` (PROTOCOL chưa nêu); `dry` v4 trả `expand` + `mismatch` (PROTOCOL chưa chốt dạng).
- Tăng tốc motor v4: 4 bước × 25 ms rồi giữ; `dry` v4 bung tối đa 160 bước (hơn → `expand:null`).
- `run` bị từ chối khi `batt_mv` < 6600 (kể cả chưa cắm pin, chỉ USB) – thử bàn bằng USB cần hạ ngưỡng tạm.
