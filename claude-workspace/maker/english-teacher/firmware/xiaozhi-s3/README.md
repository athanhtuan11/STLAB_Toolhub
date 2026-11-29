# xiaozhi-s3 – Cú Bông bản ESP32-S3, trò chuyện trực tiếp (bé ngắt lời bằng giọng)

xiaozhi-esp32 v2.5.2 (bản ghim `community/78-xiaozhi-esp32`, commit 49b4380, **chỉ đọc**) cho ESP32-S3 N16R8 + mic INMP441 + ampli MAX98357A.
Không có codec trả tham chiếu loa → AEC trên bo dùng **tham chiếu phần mềm**. Spec: `spec-s3-realtime.md`. Bản A1S: `../xiaozhi-a1s/` (không đụng).

## Sync / build / nạp
```
powershell -NoProfile -ExecutionPolicy Bypass -File sync.ps1     # chép bản ghim -> C:\xzb\s3, thêm bo stlab-s3, áp patches, ghi sdkconfig.defaults
powershell -NoProfile -ExecutionPolicy Bypass -File build.ps1    # ESP-IDF 6.1, log build.log, xóa .bin cũ trước khi build
python check_s3.py                                               # gate
```
Máy chủ lab lấy từ biến `STLAB_XIAOZHI_SERVER` (không đặt thì dùng IPv4 LAN máy này) → `CONFIG_OTA_URL=http://<ip>:8003/xiaozhi/ota/`.
`build-src` là junction tới `C:\xzb\s3` (đường thật phải ngắn, xem README A1S). Lần build đầu tải ~74 component, mất lâu; nếu bị ngắt giữa chừng
thì xóa `C:\xzb\s3\managed_components` rồi build lại (thư mục dở dang gây `FileExistsError`).
Nạp (khi Tuan đồng ý, sẽ đè firmware đang có): `idf.py -p COMx flash monitor` chạy từ `C:\xzb\s3` trong PowerShell đã kích hoạt IDF 6.1.

Patch: `0001` đăng ký bo (Kconfig `BOARD_TYPE_STLAB_S3` + CMake) và thêm bo vào `depends on` của `USE_DEVICE_AEC`; `0002` móc `stlab_afe_out_hook`
(weak) trong `afe_audio_engine.cc` để log RMS sau AFE. Có `USE_DEVICE_AEC` thì xiaozhi tự vào `kListeningModeRealtime` (gửi `listen mode=realtime`,
máy chủ `bridge.py` bật `full_duplex`).

## Wi-Fi
`python wifi-nvs.py --port COMx [--ssid TEN] [--server IP]` (bản sao `../xiaozhi-a1s/wifi-nvs.py`, chỉ đổi `--chip esp32s3`; mật khẩu lấy từ Windows, không lưu file).
Phân vùng `partitions/v2/16m.csv`: `nvs` ở **0x9000**, dài 0x4000 – giống 4m.csv của A1S nên offset/size không đổi (đã đối chiếu file).

## Sơ đồ chân (mức 3,3 V)
| Chức năng | GPIO |
|---|---|
| INMP441 WS / SCK / SD | 4 / 5 / 6 (chân L/R nối GND → kênh trái; VDD 3,3 V) |
| MAX98357A DIN / BCLK / LRC | 7 / 15 / 16 (VIN 5 V hoặc 3,3 V theo module; SD để hở/nối VIN) |
| Nút nói NGOÀI (switch MX 2 chân: GPIO1 ↔ GND, pull-up nội) | 1 |
| Nút BOOT (chìm trong vỏ, chỉ để thử trên bàn, cùng hành vi) | 0 |
| Màn TFT MSP2807 (SPI3): SCK / MOSI / CS / DC / RST / đèn nền PWM | 12 / 11 / 10 / 9 / 8 / 14 |
| Cảm ứng XPT2046 (chung SCK/MOSI): T_DO / T_CS / T_IRQ | 13 / 17 / 18 |
| LED trạng thái (WS2812 trên bo, nếu có) | 48 |
GPIO35–37 bị PSRAM octal (N16R8) chiếm – không dùng. Nút: chạm = mở/đóng phiên, chạm lúc cô nói = ngắt, giữ lâu = ngủ (chạm lúc ngủ = nói ngay); vỏ không có nút âm lượng (GPIO39/40 để trống). GPIO1 là RTC GPIO nên dùng được làm chân đánh thức deep sleep nếu bật sau này.

## AEC phần mềm (`boards/stlab-s3/stlab_loopback_codec.*`)
- `Write()`: áp âm lượng, ghi ra MAX98357A **và** chép mẫu (thang 16 bit) vào vòng đệm PSRAM 16384 mẫu.
- `Read()`: trả xen kẽ `[mic, ref, mic, ref…]` (`input_channels_=2`, `input_reference_=true`) – đúng định dạng `"MR"` của `afe_audio_engine.cc`
  (kênh 0 = M, kênh 1 = R; `HandleVoiceResult` lấy `data[i]` bước `channels` làm mic). Loa im / thiếu mẫu → ref = 0.
- Vào/ra 16 kHz, nên ref không đổi tần số.

### Chỉnh `STLAB_AEC_REF_DELAY_MS` (`boards/stlab-s3/config.h`, mặc định 100)
Log mỗi ~5 s khi cô đang nói: `[AEC] delay=100 ms rms mic=… ref=… afe_out=…`.
1. Để cô nói (phát bài/bíp), **không ai nói** gần mic. Nhìn `afe_out` so với `mic`: càng nhỏ hơn mic càng tốt (vọng bị khử).
2. Đổi trễ ±20 ms (khoảng 0–200), build lại, so `afe_out`; chọn giá trị làm `afe_out/mic` nhỏ nhất. Nếu `ref=0` khi loa đang phát → vòng đệm không nạp (kiểm `StlabAEC` log đầu).
3. Còn vọng nhiều: tăng khoảng cách/cách âm mic–loa, giảm âm lượng, rồi nâng `STLAB_BARGE_THRESHOLD` / `STLAB_BARGE_MS` bên máy chủ.
Giá trị 100 ms là **ước tính** (hàng đợi DMA phát 6×240 mẫu = 90 ms + ~10 ms loa→mic), chưa đo trên bo.

## Máy chủ (cầu nối Gemini Live)
`server/live/duplex.py` `BargeGate`: lúc cô nói chỉ coi là bé ngắt lời khi xác suất Silero ≥ `STLAB_BARGE_THRESHOLD` (0,7) liên tục ≥ `STLAB_BARGE_MS` (240 ms);
trước đó gửi số 0. Log `[BARGE]`. Gate: `server/test_full_duplex.py`. Khởi động lại máy chủ để nạp mã mới (không làm trong phiên này).

## Màn + cảm ứng (spec-display.md, 2026-11-28)
- `boards/stlab-s3/owl_eyes_display.*`: chỉ hiện đôi mắt Cú Bông (Nghe/Nói/Khen/Ngủ/Chờ/Nghĩ/Lỗi + màn cài Wi-Fi cho người lớn), 320 × 240 ngang, đèn nền PWM GPIO14 (trần 60 %).
- Cờ chip trong `config.h`: `STLAB_LCD_ST7789 0` = ILI9341 (mặc định, theo LCDWiki), `1` = ST7789 (theo shop) → build lại. Hướng xoay/lật/đảo màu: `DISPLAY_SWAP_XY/MIRROR_X/MIRROR_Y/INVERT_COLOR/RGB_ORDER`.
- Cảm ứng dùng component `atanisoft/esp_lcd_touch_xpt2046 ^1` (patch `0003`; không có bản `espressif/...` trên registry). Không cắm màn thì bo vẫn chạy (không reset).
- **Chưa thử hàng thật**: hướng xoay, màu, ngưỡng cảm ứng.

## Màn tương tác chữ viết (spec-literacy.md, 2026-11-28)
- Thẻ từ (A), chọn 1 trong 2 (B), chữ cái đầu (C), sticker (D) vẽ trong `OwlEyesDisplay`; mắt thu nhỏ ở dải trên. Máy chủ gọi MCP `self.screen.show_word|show_pick|show_letter|show_stickers|clear`; chạm thẻ → bo gửi notification `notifications/stlab_touch` (`screen`, `word`, `correct`), chỉ khi kênh đang mở.
- Hình: `assets/make_pics.py` đọc từ mới Seed 1–3 (`lessons-seed/ROADMAP.md`) + `assets/pic-map.yaml` (word → mã Twemoji, `null` = không có hình đúng nghĩa → chỉ hiện chữ), tải PNG 72×72 → `assets/pics/*.bin` (RGB565A8, gitignore, sinh lại được). `sync.ps1` chạy script rồi chép vào `stlab-pics`; patch `0004` đưa vào phân vùng assets bằng `DEFAULT_ASSETS_EXTRA_FILES`. Phân vùng assets KHÔNG cập nhật qua OTA: hình mới phải nạp USB một lần (`esptool` ghi `generated_assets.bin` vào phân vùng `assets`).
- Phông: Andika Bold (SIL OFL, `assets/fonts/OFL.txt`) cỡ 52/34/120 → `boards/stlab-s3/andika_bold_*.c` (sinh bằng `assets/gen_fonts.py`, cần node/npx).
- Cảm ứng → pixel: `TOUCH_SWAP_XY`, `TOUCH_MIRROR_X`, `TOUCH_MIRROR_Y` trong `config.h` (mặc định theo màn, CHƯA thử thật).
- Hình: Twemoji © Twitter, Inc và người đóng góp – CC BY 4.0 (https://github.com/twitter/twemoji, bản 14.0.2).

## Chưa chắc (cần đo trên bo)
- Trễ tham chiếu tối ưu; INMP441 qua `>>12` của xiaozhi có thể bão hòa khi nói to sát mic (nếu `rms mic` ~ 32000 thì đổi dịch bit).
- Chân LED 48 là WS2812 trên phần lớn devkit N16R8; không sáng thì bỏ qua.

## OTA (2026-11-13)
- Phiên bản STLab nằm ở `VERSION` (dạng `2.5.2.1`, 4 số: `ParseVersion` của ota.cc chấp nhận số đoạn bất kỳ, bản dài hơn cùng tiền tố tính là mới); `sync.ps1` đặt `PROJECT_VER` bản chép theo file này.
- Phát hành: `powershell -NoProfile -ExecutionPolicy Bypass -File release.ps1 -Bump` (hoặc `-Version x.y.z.w`): sync + build thật + `check_s3.py`, đọc version trong `xiaozhi.bin` (phải khớp), chép `server/data/firmware/s3/xiaozhi-<ver>.bin` + `manifest.json` (sha256, size). Giữ 3 bản, cũ hơn vào `server/backup/<ngày>-firmware-cu/`. Không nạp bo, không restart máy chủ.
- Bo hỏi `POST /xiaozhi/ota/` mỗi lần khởi động; `bridge.py` chỉ trả URL khi chip `esp32s3` + board `stlab-s3` + version bo cũ hơn manifest + sha256/file khớp. Có bản mới thì bo tải, ghi phân vùng app (không cập nhật assets) rồi tự khởi động lại; bản bằng nhau thì không làm gì (không vòng lặp).
- A1S (ESP32, 4 MB, không khe OTA) không bao giờ nhận URL. Tắt khẩn cấp: biến môi trường `STLAB_OTA_DISABLE=1` (rồi restart máy chủ).
- Rollback: `CONFIG_BOOTLOADER_APP_ROLLBACK_ENABLE=y` đã bật trong sdkconfig build → bản mới hỏng (không tự xác nhận) thì bootloader quay về khe cũ. Cần bản 2.5.2 đang chạy trên bo đã có bootloader này (bootloader chỉ đổi qua USB).
- Lần đầu KHÔNG cần USB: bản 2.5.2 trên bo đã có client OTA; chỉ cần Wi-Fi + máy chủ chạy bản bridge.py mới (restart máy chủ 1 lần).

## Lý do reset qua OTA (2.5.2.10, 2026-11-29)
- Không cần COM: lúc khởi động bo đọc `esp_reset_reason()` (POWERON, BROWNOUT, PANIC, INT_WDT, TASK_WDT, WDT, SW, EXT, DEEPSLEEP…) và gửi khối `"stlab_boot"` trong JSON `POST /xiaozhi/ota/` (override `GetSystemInfoJson` trong `boards/stlab-s3/stlab_s3.cc`, không đụng file upstream).
- Một struct `RTC_NOINIT_ATTR` (magic + checksum) do esp_timer 1 s cập nhật: uptime, min free heap nội bộ, min free PSRAM của lần chạy trước + `boot_count`. `rtc_valid=false` khi vừa cắm nguồn (POWERON) hoặc RTC hỏng; vẫn gửi `reset_reason`.
- Máy chủ: dòng log `[BOOT] <mac> <ver> reset=… prev_uptime=…s prev_heap=… prev_psram=… boot#…` trong `runtime/live.log` + 1 dòng JSON/lần trong `server/runtime/boot.jsonl`. Cần restart máy chủ để nạp `bridge.py` mới. Gate: `server/test_ota.py`.
- Đọc: `BROWNOUT` = sụt nguồn (ampli + màn chung 5 V); `PANIC/*_WDT` = lỗi phần mềm (xem `prev_min_heap`); `SW` = tự khởi động lại (OTA, nút).
