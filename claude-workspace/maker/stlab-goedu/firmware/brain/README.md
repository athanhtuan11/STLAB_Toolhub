# Firmware bộ não v0.1 (block-coding-brain)

ESP32-S3-DevKitC-1 N16R8 + L9110S + cổng RJ45 A/B (C/D dự phòng). Nhận chương trình v2/v3 qua WebSocket `/ws`, thông dịch, điều khiển
servo / motor / đèn / nút chạm. Giao thức: `../../protocol/PROTOCOL.md` mục 4, 6–11 (nguồn duy nhất). Spec: `../spec-fw-brain-v01.md`.
**Chưa thử trên mạch thật** – chưa nạp lần nào.

## An toàn
- Pin 2S 7,4 V qua buck 5 V (Pololu S9V11F5) vào chân 5V của DevKit; **không** cấp pin thẳng vào 5V. Không cắm USB khi công tắc pin bật.
- Motor: PWM 20 kHz, duty tối đa `MOTOR_DUTY_MAX` = 60 %, dốc tăng 200 ms; chân L9110S chỉ có điện khi cổng đọc được `motor`.
- Dừng (`stop`, nút GPIO14, pin < 6400 mV liên tục 2 s, hết 5 phút chờ chạm): IA = IB = 0 trong ≤ 50 ms, servo giữ góc, đèn tắt.
- Khóa OTA và mật khẩu Wi-Fi nằm trong NVS (lệnh UART0 `WIFI`, `OTAKEY`, `NAME` như xe), không ghi vào mã/log.

## Build + test
```
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1      # -> build\block_coding_brain.bin
..\.venv-host\Scripts\python.exe -m pytest -q tests                # golden v2 + v3 + static
```
`build.ps1` chép `../../app-tablet/dist/index.html.gz` vào `main/www/` (thiếu thì dùng `main/placeholder.html` + WARN; không chạy
`app-tablet/build.py`). OTA: `ota.py` (khóa từ biến môi trường `STLAB_BRAIN_OTA_KEY`); cài Wi-Fi/tên: `wifi-setup.py`.
Mạng: STA từ NVS, 20 s không nối được → AP `brain-<màu>`; mDNS `<tên>.local` (mặc định `bo-nao-xanh`).

## Chân GPIO (`main/pins.h`, khớp `../../hardware/brain-wiring.yaml`)
| Chức năng | GPIO |
|---|---|
| Cổng A: ID (ADC1) / SIG_A / EN 5 V | 1 / 4 / 11 |
| Cổng B: ID / SIG_A / EN | 2 / 5 / 12 |
| Cổng C, D (dự phòng, `PORT_COUNT` = 2): ID · SIG_A · EN | 8, 9 · 6, 7 · 13, 21 |
| L9110S kênh 1 (A) IA / IB · kênh 2 (B) IA / IB | 39 / 40 · 41 / 42 |
| Pin (chia áp 1/3, ADC1) · nút Dừng · LED RGB bo | 10 · 14 · 38 |

## Cấu trúc
`main/prog.c` thông dịch (C thuần, test host) · `ports.c` đọc ID + chống dội nút · `act.c` servo/motor/đèn · `adc.c` ADC1 dùng chung ·
`batt.c` · `led.c` đèn trạng thái · `netcfg.c` Wi-Fi/mDNS/UART (chép từ xe) · `main.c` WebSocket, chạy chương trình, OTA.

## TODO còn mở (cần mạch thật / chốt phần cứng)
- Điện trở ID thật (servo 1 k, nút 2,2 k, đèn 4,7 k, motor 10 k) → ngưỡng mV trong `ports.c`; pull-up 10 kΩ.
- Điện trở chia áp pin (`DIVIDER` 3 trong `batt.c`) và ngưỡng 6600 / 6400 mV; duty motor 60 % theo điện áp định mức motor vàng/030.
- Chiều quay motor (`MOTOR1_POLARITY`, `MOTOR2_POLARITY` trong `act.c`); LED RGB DevKitC-1 v1.0 là GPIO48 (hiện 38).
- Số LED khối đèn (hiện 1); ESP32-S3 chỉ có 4 kênh RMT TX (1 dùng cho LED bo) → tối đa 3 khối đèn cùng lúc; mức nhấn nút (hiện thấp).
- Công tắc nguồn cổng (EN) + PTC chưa chọn; cổng C/D chưa có kênh L9110S.
- `run` bị từ chối khi `batt_mv` < 6600 (kể cả chưa cắm pin, chỉ USB) – thử bàn bằng USB cần hạ ngưỡng tạm.
