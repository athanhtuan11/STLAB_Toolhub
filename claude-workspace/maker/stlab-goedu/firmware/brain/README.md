# Firmware HUB chung v0.4 (thư mục `brain/`, project `block_coding_brain`)

**Đây là firmware của HUB chung 4 cổng** (Tuan 2026-12-14: 1 hub cho cả 3 cấp); tên thư mục `brain/` giữ để khỏi vỡ đường dẫn, tên máy mặc định
`hub-xanh` (mDNS `<tên>.local`, AP `hub-<màu>`). ESP32-S3-DevKitC-1 N16R8 + 2 × L9110S (4 kênh motor) + 4 cổng RJ45 A–D + ma trận 5×5 WS2812
+ loa PWM + nút Chạy / Chọn. Nhận chương trình **v2, v3, v4** qua WebSocket `/ws`. Giao thức: `../../protocol/PROTOCOL.md` mục 4, 6–15
(nguồn duy nhất). Chân: `../../hardware/hub-wiring.yaml`. Spec: `../spec-fw-brain-v01.md` (mục v0.4) + `../spec-fw-hub-v04.md`.
**Chưa thử trên mạch thật** – chưa nạp lần nào (v0.4 chỉ build + test trên máy).

## An toàn
- Pin 2S 7,4 V qua buck 5 V vào chân 5V của DevKit; **không** cấp pin thẳng vào 5V. Không cắm USB khi công tắc pin bật.
- Motor: PWM 20 kHz, duty tối đa `MOTOR_DUTY_MAX` = 60 % (tốc độ 100 % của khối = 60 % duty), dốc tăng; 8 chân IN của L9110S luôn LOW lúc lên điện và chỉ có PWM khi ID cổng = `motor`.
- Ma trận 25 LED: độ sáng ≤ 20 % (`MATRIX_MAX_PCT`, giới hạn dòng 5 V). Đèn khối + LED bo ≤ 25 %.
- Dừng (`stop`, **nút Chạy GPIO14 khi đang chạy**, pin < 6400 mV liên tục 2 s, hết 5 phút chờ sự kiện): IA = IB = 0 trong ≤ 50 ms, servo giữ góc, đèn + ma trận + loa tắt. Nút Chạy khi rảnh = chạy lại chương trình nạp gần nhất (RAM, mất khi tắt nguồn). Pin < 6600 mV khi rảnh: ma trận hiện dấu chấm than, `run` bị từ chối.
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
| Cổng A / B / C / D: ID (ADC1) | 1 / 2 / 6 / 7 |
| Cổng A / B / C / D: SIG_A | 4 / 5 / 15 / 16 |
| L9110S #1: A (cổng A) IA·IB · B (cổng B) IA·IB | 39·40 · 41·42 |
| L9110S #2: A (cổng C) IA·IB · B (cổng D) IA·IB | 17·18 · 21·47 |
| Ma trận DIN · nút Chạy · nút Chọn · loa PWM | 13 · 14 · 12 · 11 |
| I2C gyro SDA·SCL (chỉ khai báo, chưa có driver) · đo pin (ADC1) · LED RGB bo | 8·9 · 10 · 38 |
Bỏ: chân EN 5 V từng cổng (thay PTC trên mạch), nút Dừng riêng (GPIO14 nay là nút Chạy).

## Cấu trúc
`main/prog.c` v2/v3 (C thuần, test host) · `prog4.c` v4: kiểm + chuẩn hóa + bung + `mismatches4` (C thuần, golden-v4) · `run4.c` thông dịch cây v4 +
bộ quyết định sự kiện/nút (C thuần, phần cứng qua `p4_hal_t`, test bằng đồng hồ ảo `tests/run_sim4.c`) · `portid.h` ngưỡng ID · `ports.c` đọc ID + chống dội nút chạm ·
`act.c` servo/motor/đèn (mỗi cổng đúng 1 kênh LEDC: servo trên SIG hoặc motor trên IA/IB; 4 + 1 kênh loa ≤ 8 kênh LEDC) · `matrix.c` 5×5 ·
`sound.c` loa (LEDC timer 2, gam Đô C4–C6) · `adc.c` · `batt.c` · `led.c` LED bo · `netcfg.c` Wi-Fi/mDNS/UART · `main.c` WebSocket, runner, nút, OTA.

## TODO còn mở (cần mạch thật / chốt phần cứng)
- Điện trở ID thật (servo 1 k, nút 2,2 k, đèn 4,7 k, motor 10 k) → ngưỡng mV trong `ports.c`; pull-up 10 kΩ.
- Điện trở chia áp pin (`DIVIDER` 3 trong `batt.c`) và ngưỡng 6600 / 6400 mV; duty motor 60 % theo điện áp định mức motor vàng/030.
- Chiều quay motor (`MOTOR1_POLARITY`, `MOTOR2_POLARITY` trong `act.c`; cổng C/D = +1); LED RGB DevKitC-1 v1.0 là GPIO48 (hiện 38).
- Số LED khối đèn (hiện 1); **ESP32-S3 chỉ có 4 kênh RMT TX**: ma trận 1 + LED bo 1 → còn 2 khối đèn cùng lúc (khối đèn thứ 3, 4 không sáng; cân nhắc bỏ LED bo); mức nhấn nút (hiện thấp).
- Loa: biên độ 50 % duty chưa hạ (bảo vệ tai trẻ), chọn mạch khuếch đại; gyro I2C chưa chọn (`hub.imu:false`).
- Nút Chạy/Chọn chống dội 30 ms theo nút thật; `done` của chuỗi `when_btn` gửi `chain:"sel"` (PROTOCOL chưa nêu); `dry` v4 trả `expand` + `mismatch` (PROTOCOL chưa chốt dạng).
- Tăng tốc motor v4: 4 bước × 25 ms rồi giữ; `dry` v4 bung tối đa 160 bước (hơn → `expand:null`).
- `run` bị từ chối khi `batt_mv` < 6600 (kể cả chưa cắm pin, chỉ USB) – thử bàn bằng USB cần hạ ngưỡng tạm.
