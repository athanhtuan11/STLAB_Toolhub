# Spec 2.5.2.14: sửa cảm ứng chết + màn chữ liên tục trong bài học – Claude viết 2026-11-29

Bối cảnh (log 2026-11-29 15:10–15:15, bo 2.5.2.13): Tuan chạm màn → bridge **không nhận** `[CTRL]`/`[SCREEN] cham` nào.
Tuan: "bài học thì đọc phải hiển thị chữ liên tục, không nhảy màn hình".

## Nguyên nhân (đã đọc mã, có nguồn)
1. **Cảm ứng:** driver `atanisoft/esp_lcd_touch_xpt2046` (`C:\xzb\s3\managed_components/.../esp_lcd_touch_xpt2046.c` dòng 23–27):
   `CONFIG_XPT2046_INTERRUPT_MODE` mặc định **n** → mọi lệnh đọc (Z1/Z2/X/Y) gửi bit PD0 = 1 = "ADC bật, **PENIRQ tắt**".
   `PollTouch` (owl_eyes_display.cc ~dòng 720) chỉ đọc khi T_IRQ (GPIO18) mức thấp → sau lần đọc đầu tiên PENIRQ bị tắt,
   T_IRQ nằm cao mãi (pull-up) → không bao giờ nhận chạm nữa.
2. **Nhảy màn:** thẻ từ tự về đôi mắt sau `kWordTimeoutMs` = 8 s → giữa 2 từ của bài màn nhảy mắt to ↔ thẻ.
3. **Mất chữ giữa buổi:** bridge `screen_call` gặp **1** lần `TimeoutError` là đặt `screen_ok = False` cả phiên
   (log 08:47:44 `[SCREEN] self.screen.show_word loi TimeoutError -> tat man chu`).

## Phần BO (firmware `firmware/xiaozhi-s3`)
- B1. `sdkconfig.stlab`: thêm `CONFIG_XPT2046_INTERRUPT_MODE=y` (PD0 = 0 → PENIRQ bật giữa các lần đọc). Giữ cổng T_IRQ trong PollTouch.
- B2. Hiệu chỉnh: `config.h` thêm `TOUCH_RAW_X_MIN/MAX`, `TOUCH_RAW_Y_MIN/MAX` (đơn vị: giá trị driver trả, 0..4095), mặc định
  `0/4095` + `// TODO đo từ log [TAP]`. PollTouch: `u = clamp((raw - min) / (max - min), 0, 1)` trước swap/mirror.
- B3. Chẩn đoán qua Wi-Fi (không cần USB): mỗi lần chạm được chấp nhận → `ESP_LOGI` + (chỉ khi kênh mở, như stlab_control)
  notification `{"jsonrpc":"2.0","method":"notifications/stlab_tap","params":{"x":..,"y":..,"rx":..,"ry":..,"z":..,"hit":"<ten>"}}`
  với `hit` ∈ hằng cố định: `vol_up|vol_down|next|prev|topic|sleep|card|eyes|overlay|wake`. Không gửi từ task esp_timer: ghi vào
  biến atomic, gửi ở Tick() (đã có quy tắc này).
- B4. **Thẻ từ không tự về mắt khi đang trong phiên:** CardTick: nếu trạng thái là Listening/Speaking/Connecting thì dời
  `card_deadline_ms_ = now + card_timeout_ms_` (thẻ giữ tới khi từ mới thay hoặc phiên kết thúc); Idle/ngủ/Wi-Fi → về mắt như cũ
  (Idle: sau 8 s). Từ mới thay tại chỗ (BeginCard không fade qua mắt – đã đúng, giữ nguyên).
- B5. Bản 2.5.2.14 (`VERSION`).
- Không đổi âm thanh/AEC/nút nói/OTA/giao thức cũ.

## Phần MÁY CHỦ (`server/live`)
- S1. `screen_call`: chỉ tắt màn cả phiên khi bo trả `error` (tool không tồn tại). `TimeoutError` → đếm; **3 lần liên tiếp** mới tắt,
  thành công thì đếm về 0. Log `[SCREEN] {tool} timeout (n/3)`.
- S2. Nhận `notifications/stlab_tap` → log `[TAP] x,y raw rx,ry z=.. hit=..` (chỉ log, không chèn Gemini).
- S3. Khi đặt từ của buổi (`set_lesson_words` lần đầu trong phiên, có màn) → `screen_bg show_word` từ mới đầu tiên để màn vào chế
  độ chữ ngay từ đầu bài.

## Gate
- `firmware/xiaozhi-s3/check_touch.py` (mới, Claude viết): kiểm sdkconfig.stlab có INTERRUPT_MODE=y, config.h có 4 hằng RAW,
  PollTouch dùng chúng, có `stlab_tap`, CardTick dời deadline theo trạng thái; bản build thật có `CONFIG_XPT2046_INTERRUPT_MODE 1`
  trong `C:\xzb\s3\build\config\sdkconfig.h`.
- `check_s3.py`, `check_display.py`, `check_literacy.py` vẫn PASS. `server/test_screen_touchfix.py` (S1–S3) + test cũ
  `test_screen_controls.py test_screen_literacy.py` PASS.
