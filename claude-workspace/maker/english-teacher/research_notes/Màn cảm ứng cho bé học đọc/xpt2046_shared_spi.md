# XPT2046 dùng chung SPI với ST7789 trên ESP32-S3 (esp_lcd_touch_xpt2046 + LVGL 9): vì sao không nhận chạm

Phạm vi: MSP2807 2,8" 240×320, SPI3 dùng chung (SCK 12, MOSI 11, MISO 13 chỉ nối T_DO), LCD CS 10 @ 20 MHz DMA, touch CS 17 @ 2 MHz, T_IRQ GPIO18 đọc tay (pull-up nội) trong esp_timer 30 ms, `int_gpio_num = NC`, x_max = y_max = 4095, app bỏ kết quả đọc nếu T_IRQ đang mức cao.

Mã nguồn đã đọc trực tiếp: atanisoft/esp_lcd_touch_xpt2046 nhánh `main` (v1.0.6, commit 2025-05-12, đây cũng là bản trên registry; registry không có bản XPT2046 của Espressif), espressif/esp_lcd_touch 1.2.1 (esp-bsp master), ESP-IDF release/v5.4 `esp_lcd_panel_io_spi.c` và `spi_master.c/.h`, datasheet TI TSC2046 SBAS265G (chip mà XPT2046 sao chép).

> **Kết luận chính (độ tin cậy cao, có code + datasheet làm chứng):** với Kconfig mặc định (`CONFIG_XPT2046_INTERRUPT_MODE=n`), driver gửi mọi byte lệnh với **PD0 = 1, tức PENIRQ bị TẮT**. T_IRQ vì thế không bao giờ xuống thấp khi chạm, nên bộ lọc "T_IRQ phải ở mức thấp" của app vứt bỏ **mọi** lần đọc. Đây gần như chắc chắn là nguyên nhân số 1.

## 1. Hành vi của driver: scale, ngưỡng Z, các bit power-down, PENIRQ

### Takeaway
Driver tự scale ADC 12-bit ra 0..x_max/y_max (Kconfig `XPT2046_CONVERT_ADC_TO_COORDS`, mặc định y). Ngưỡng áp lực là `CONFIG_XPT2046_Z_THRESHOLD`, mặc định 400. Ở chế độ mặc định, mọi lệnh có PD0 = 1 nên PENIRQ bị tắt sau mỗi lần đọc. Chỉ khi bật `CONFIG_XPT2046_INTERRUPT_MODE` thì PD0 = 0 và PENIRQ mới bật lại sau mỗi lần chuyển đổi. Trong lúc đo X/Y/Z, PENIRQ luôn bị kéo xuống thấp.

### Cited Findings
- Kconfig.projbuild (menu "XPT2046"):
  - `XPT2046_Z_THRESHOLD`: int, **default 400**. "Touch pressure less than this value will be discarded."
  - `XPT2046_INTERRUPT_MODE`: bool, **default n**. "Enable this to configure the XPT2046 to output low on the PENIRQ output if a touch is detected… Note that this signal goes low normally when a read is active."
  - `XPT2046_VREF_ON_MODE`: default n.
  - `XPT2046_CONVERT_ADC_TO_COORDS`: **default y**.
  - `XPT2046_ENABLE_LOCKING`: default n. "WARNING: enabling this option may result in unintended crashes."
  - — [Kconfig.projbuild](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/Kconfig.projbuild)
- Bit power-down trong code: `#ifdef CONFIG_XPT2046_INTERRUPT_MODE → XPT2046_PD0_BIT 0x00 #else 0x01`. PD1 = 0x02 chỉ khi `VREF_ON_MODE`. Các lệnh: `Z_VALUE_1 = 0xB0|PD`, `Z_VALUE_2 = 0xC0|PD`, `Y_POSITION = 0x90|PD`, `X_POSITION = 0xD0|PD`. Mặc định vì thế là 0xB1/0xC1/0x91/0xD1 (PD = 01). — [esp_lcd_touch_xpt2046.c L23-49](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c)
- Datasheet, bảng 5: PD1 PD0 = 00 → PENIRQ **Enabled** (power-down giữa các lần chuyển đổi). 01 → **Disabled** (ref off, ADC on). 10 → Enabled. 11 → **Disabled**. "If the last control byte written to the TSC2046 contains PD0 = 1, the pen-interrupt output function is disabled and is not able to detect when the screen is touched… a control byte needs to be written… with PD0 = 0." — [TI TSC2046 datasheet SBAS265G, mục PENIRQ Output, tr. 16](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- Datasheet: "the PENIRQ output is disabled and **low** during the measurement cycle for X-, Y-, and Z-Position… disabled and **high** during the measurement cycle for battery monitor, auxiliary input, and chip temperature." Khi PD0 = 0, PENIRQ "is enabled at the end of the conversion… falling edge of DCLK after bit 1." Datasheet khuyên: "the processor mask the interrupt PENIRQ is associated with whenever the processor sends a control byte." — [TSC2046 datasheet tr. 16](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- Datasheet: pull-up nội của PENIRQ danh định **50 kΩ** (dao động 36–67 kΩ; bản -90 dùng 90 kΩ). Để đảm bảo mức thấp 0,35×VCC, tổng điện trở X+ đến Y− phải **< 21 kΩ**. — [TSC2046 datasheet tr. 16](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- Ở `INTERRUPT_MODE`, hàm init chỉ đọc thanh ghi BATTERY (để vào power-down, PD = 00) **nếu `int_gpio_num != NC`**. `read_data` chỉ kiểm `gpio_get_level(int_gpio_num)` khi INTERRUPT_MODE bật **và** int_gpio khác NC: mức cao thì trả 0 điểm mà không đọc SPI. Thay đổi này có từ PR #11 (v1.0.6). Lý do PR: "interrupt mode only works in low power mode… there isn't a single read operation that would enable low power mode." — [source L95-128, L173-189](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c); [PR #11](https://github.com/atanisoft/esp_lcd_touch_xpt2046/pull/11)
- Thuật toán `read_data`:
  - Đọc Z1, Z2 rồi tính `z = (z1>>3) + (4096 - (z2>>3))`.
  - Nếu `z >= CONFIG_XPT2046_Z_THRESHOLD`: đọc X một lần rồi bỏ, sau đó đọc `CONFIG_ESP_LCD_TOUCH_MAX_POINTS` cặp X/Y. Cặp chỉ hợp lệ khi `50 <= raw <= 4046` trên cả hai trục.
  - Cần ≥ 1 cặp hợp lệ (nếu MAX_POINTS = 1) hoặc ≥ MAX_POINTS/2. Thiếu thì `z = 0, points = 0`.
  - Khi đủ: scale `raw/4096 * x_max` (nếu CONVERT bật) rồi lấy trung bình.
  - `strength` là giá trị z.
  - — [source L167-265](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c)
- `xpt2046_get_xy` **xóa** dữ liệu sau khi lấy (`tp->data.points = 0`). Điểm chạm chỉ được log ở mức `ESP_LOGD(TAG "xpt2046", "Touch point: %dx%d")`. — [source L267-309](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c)
- esp_lcd_touch 1.2.1:
  - `esp_lcd_touch_get_data()` gọi `get_xy`. Nếu không chạm thì trả `ESP_OK` ngay, `*point_cnt = 0`, mảng `data` **không** được memset.
  - Nếu có chạm thì chạy `process_coordinates` (nếu có), rồi mirror_x (`x = x_max - x`), mirror_y, swap_xy bằng phần mềm.
  - `esp_lcd_touch_get_coordinates` bị đánh dấu deprecated ("will be removed in version 2.0.0").
  - Component yêu cầu IDF ≥ 5.2.
  - — [esp_lcd_touch.c](https://github.com/espressif/esp-bsp/blob/master/components/lcd_touch/esp_lcd_touch/esp_lcd_touch.c); [esp_lcd_touch.h](https://github.com/espressif/esp-bsp/blob/master/components/lcd_touch/esp_lcd_touch/include/esp_lcd_touch.h)
- Driver khuyến nghị clock `ESP_LCD_TOUCH_SPI_CLOCK_HZ = 1 MHz`. Macro `ESP_LCD_TOUCH_IO_SPI_XPT2046_CONFIG` đặt `dc_gpio_num = NC`, `spi_mode 0`, `trans_queue_depth 3`, `lcd_cmd_bits 8`, `lcd_param_bits 8`. Datasheet đặc tả ở fCLK = 16 × 125 kHz = **2 MHz** (125 kSPS). — [esp_lcd_touch_xpt2046.h](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/include/esp_lcd_touch_xpt2046.h); [TSC2046 datasheet, Electrical Characteristics](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)

### Inferences
- **Nguyên nhân số 1 trong setup này:** INTERRUPT_MODE = n (mặc định) nên PD0 = 1 và PENIRQ bị tắt, T_IRQ không phản ánh việc chạm. App bỏ mọi lần đọc khi T_IRQ cao, nên không bao giờ có sự kiện chạm.
  - Ở trạng thái disabled ngoài chu kỳ đo, datasheet không nói rõ chân nằm ở mức nào. Thực tế nhiều khả năng giữ mức cao nhờ pull-up (CHƯA CHẮC, cần log để xác nhận).
  - **Sửa:** chọn một trong hai:
    - (a) Bỏ cổng T_IRQ, tin `point_cnt`/`strength` của driver (polling thuần, giống ESPHome khi không có interrupt_pin).
    - (b) Bật `CONFIG_XPT2046_INTERRUPT_MODE=y` **và** đặt `int_gpio_num = GPIO_NUM_18` để driver tự kiểm PENIRQ, rồi bỏ cổng tay.
- Nếu vẫn giữ cổng tay ở chế độ interrupt: đọc T_IRQ ngay trong lúc một transaction X/Y/Z đang chạy sẽ thấy mức thấp giả (đúng như datasheet mô tả). Ngược lại, sau lệnh có PD0 = 1, chạm thật cũng không kéo chân xuống. Cổng tay chạy trong một context khác (esp_timer) không đồng bộ với SPI nên dễ sai cả hai chiều.
- Với x_max = y_max = 4095 và CONVERT = y, giá trị trả về ≈ raw × 4095/4096, nghĩa là gần như raw. Muốn hiệu chuẩn sạch thì tắt CONVERT và hiệu chuẩn trong `process_coordinates`.
- `get_xy` xóa dữ liệu sau mỗi lần lấy. Nếu có **hai nơi tiêu thụ** cùng một handle (ví dụ indev LVGL / esp_lvgl_port và timer tay đều gọi `get_data`), một bên sẽ luôn nhận 0 điểm.

### Gaps
- Mức của PENIRQ khi đang PD0 = 1 và CS cao: datasheet không ghi rõ. Cần đo bằng log hoặc đồng hồ.
- Hành vi của các chip clone (HR2046…) với các bit PD có thể khác TI: chưa có datasheet HR2046 đáng tin.

## 2. Dùng chung bus giữa panel IO của LCD (DMA, hàng đợi) và XPT2046 (polling rx_param)

### Takeaway
ESP-IDF hỗ trợ dùng chung bus an toàn qua bus lock. `rx_param` gọi `spi_device_acquire_bus(portMAX_DELAY)`, hàm này chờ mọi transaction đang có trên bus xong rồi mới đọc. Dùng chung vì thế không làm hỏng dữ liệu, nhưng **lần đọc touch bị chặn trong lúc LCD đang flush**. Hai cách hỏng thật sự hay gặp: MISO không được khai báo trong `spi_bus_config_t`, hoặc SDO của LCD cũng nối vào MISO.

### Cited Findings
- `esp_lcd_new_panel_io_spi` tạo device với `SPI_DEVICE_HALFDUPLEX` và `queue_size = trans_queue_depth`. — [esp_lcd_panel_io_spi.c (v5.4)](https://github.com/espressif/esp-idf/blob/release/v5.4/components/esp_lcd/spi/esp_lcd_panel_io_spi.c)
- `panel_io_spi_rx_param`:
  - `spi_device_acquire_bus(..., portMAX_DELAY)`, rồi thu hồi transaction đang treo **của chính device đó**.
  - Gửi byte lệnh (polling, `SPI_TRANS_CS_KEEP_ACTIVE`), sau đó transaction thứ hai chỉ nhận `rxlength = param_size*8`. CS nhả ở cuối, rồi `spi_device_release_bus`.
  - Lỗi trả về dạng "spi transmit (polling) command failed" / "param failed". Driver XPT2046 bọc lại thành "XPT2046 read error!".
  - — [esp_lcd_panel_io_spi.c L261-314](https://github.com/espressif/esp-idf/blob/release/v5.4/components/esp_lcd/spi/esp_lcd_panel_io_spi.c)
- `tx_color` cũng `acquire_bus`, đẩy các chunk vào hàng đợi (`spi_device_queue_trans`) rồi `release_bus` **trong khi các transaction có thể vẫn đang treo**. — [esp_lcd_panel_io_spi.c L316-400](https://github.com/espressif/esp-idf/blob/release/v5.4/components/esp_lcd/spi/esp_lcd_panel_io_spi.c)
- Tài liệu API: `spi_device_acquire_bus`: "Transactions to all other devices will be put off until spi_device_release_bus is called. @note The function will wait until all the existing transactions have been sent." Tham số `wait` "Currently MUST set to portMAX_DELAY". — [spi_master.h (v5.4)](https://github.com/espressif/esp-idf/blob/release/v5.4/components/esp_driver_spi/include/driver/spi_master.h)
- Issue #3: ai đó chỉ thấy "Touch Data 0, 0, 4096" hoặc "480, 320, 4096" liên tục. Nguyên nhân là **T_DO không được nối về MISO của ESP**. Họ đã tháo SDO của LCD ra khỏi MISO theo lvgl_esp32_drivers#91 nhưng quên nối T_DO thay vào. — [atanisoft issue #3](https://github.com/atanisoft/esp_lcd_touch_xpt2046/issues/3)
- LCDwiki MSP2807: chân 9 SDO(MISO) "if you do not need to the read function, you can not connect it". Chân 13 là T_DO. Logic IO 3,3 V TTL. — [LCDwiki MSP2807](http://www.lcdwiki.com/2.8inch_SPI_Module_ILI9341_SKU:MSP2807)

### Inferences
- Bus lock đảm bảo LCD và touch không trộn transaction, nên **dùng chung bus tự nó không làm mất chạm**. Không cần host riêng để sửa lỗi "không có chạm". Host riêng chỉ đáng làm khi muốn touch không bị chặn bởi các lần flush lớn.
- **Kiểm phép tính raw để chẩn đoán MISO:**
  - MISO cứ đọc 0x0000 (không cấu hình MISO, dây hở có pull-down, hoặc SDO LCD kéo xuống): z1 = 0, z2 = 0, nên z = 4096 ≥ 400. Nhưng X = 0 < 50 bị loại, nên luôn 0 điểm, `strength` hoặc z trả 0.
  - MISO đọc 0xFFFF (hở có pull-up hoặc thả nổi lên cao): z1>>3 = 8191, z2>>3 = 8191. Tính trong uint16 cho z = 4096, X = 8191 > 4046 cũng bị loại, nên luôn 0 điểm.
  - Vậy MISO hỏng **không tạo ra lỗi** (`ESP_OK`), chỉ cho 0 điểm. Phải log raw mới thấy.
- Cần chắc chắn `spi_bus_config_t.miso_io_num = 13` (không phải -1) khi gọi `spi_bus_initialize(SPI3_HOST, …)`.
- Trên MSP2807 phải chắc chắn chân SDO(MISO) của LCD **không** nối vào GPIO13. Các tham chiếu cộng đồng (lvgl_esp32_drivers#91 được trích trong issue #3) cho thấy SDO của controller LCD loại này có thể không ở trạng thái high-Z và tranh chấp MISO. CHƯA tự đọc được #91. Với ST7789, chưa có nguồn chính thức về tri-state của SDO.
- esp_timer: nếu `esp_lcd_touch_read_data` được gọi trong callback esp_timer, nó có thể chặn (`portMAX_DELAY`) tới khi hàng đợi DMA của LCD xong. Điều này làm trễ mọi esp_timer khác, và là **bất hợp lệ** nếu dùng dispatch kiểu ISR (`ESP_TIMER_ISR`). Nên gọi trong `read_cb` của indev LVGL (task LVGL) hoặc một task riêng.
- GPIO11/12/13 là chân IO_MUX của FSPI (SPI2). Dùng cho SPI3 thì đi qua GPIO matrix. LCD đã chạy ổn ở 20 MHz nên không phải nguyên nhân, nhưng nên ghi chú. (Đây là kiến thức chung về ESP32-S3, không trích nguồn trong phiên này.)

### Gaps
- Chưa xác minh được trong `spi_master.c` rằng `acquire_bus` của device B chờ cả các transaction **đã xếp hàng nhưng chưa thu hồi** của device A, ngoài câu @note trong header. Thực tế cộng đồng cho thấy hoạt động.
- Mức logic MOSI khi transaction chỉ-nhận ở chế độ half-duplex (XPT2046 có thể hiểu nhầm bit START nếu DIN cao): không tìm thấy nguồn. Driver này chạy ổn với nhiều người nên khả năng thấp.

## 3. Dải raw điển hình và cách hiệu chuẩn, xoay/lật cho landscape

### Takeaway
Raw điển hình trên panel 2,8" vào khoảng 200–3900 và khác nhau theo từng tấm, nên phải hiệu chuẩn từng máy. Khuyến nghị: tắt `XPT2046_CONVERT_ADC_TO_COORDS` và hiệu chuẩn trong `process_coordinates`. Cách hiệu chuẩn có thể là min/max 4 cạnh (đơn giản) hoặc affine 3 điểm / bình phương tối thiểu 6 điểm (TI SLYT277). Swap/mirror dùng `flags.swap_xy/mirror_x/mirror_y` của esp_lcd_touch, áp dụng **sau** `process_coordinates`.

### Cited Findings
- ESPHome xpt2046: "it will require calibration on a per-device basis". Ví dụ x_min 280, x_max 3860, y_min 340, y_max 3860. `threshold` mặc định 400. `update_interval` 50 ms. Không có `interrupt_pin` thì component polling qua SPI. — [ESPHome XPT2046](https://esphome.io/components/touchscreen/xpt2046/)
- RandomNerdTutorials CYD (ESP32-2432S028, cùng XPT2046 2,8"): code mẫu map raw X 200–3700, Y 240–3800. Hiệu chuẩn theo TI SLYT277: `Xs = αx·x + βx·y + δx`, `Ys = αy·x + βy·y + δy`, giải bình phương tối thiểu 6 điểm. Mỗi điểm lấy 100 mẫu, bỏ mẫu lệch quá 1σ. — [RNT CYD calibration](https://randomnerdtutorials.com/esp32-cheap-yellow-display-cyd-resistive-touchscreen-calibration/)
- Một hướng dẫn thương mại (nguồn phụ, độ tin cậy thấp) nêu X ~200–3900, Y ~200–3800, Z = 0 khi không chạm và 500–3000 khi chạm. — [Zbotic](https://zbotic.in/?p=597799)
- Issue #12 (mở): người dùng ST7789 + LVGL gặp khó khi đặt xoay touch. — [atanisoft issue #12](https://github.com/atanisoft/esp_lcd_touch_xpt2046/issues/12)
- Tác giả driver (issue #1): esp_lcd_touch không có calibration hay offset, "The usage of a `process_coordinates` method would likely still be needed for calibration adjustments". Tùy chọn trả raw được thêm vào cho mục đích này. — [atanisoft issue #1](https://github.com/atanisoft/esp_lcd_touch_xpt2046/issues/1)
- Thứ tự trong `get_data`: `process_coordinates`, rồi mirror_x (`x_max - x`), mirror_y, rồi swap. — [esp_lcd_touch.c](https://github.com/espressif/esp-bsp/blob/master/components/lcd_touch/esp_lcd_touch/esp_lcd_touch.c)

### Inferences
- Quy trình gợi ý:
  - Tắt CONVERT.
  - Bật log raw (mục 5), chạm 4 góc bằng bút để lấy min/max từng trục.
  - Trong `process_coordinates`, map tuyến tính về 0..239 / 0..319 rồi kẹp biên.
  - Đặt `x_max/y_max` = độ phân giải màn (239/319 hoặc 240/320) để mirror tính đúng.
  - Sau đó chỉnh swap/mirror cho khớp hướng của `esp_lcd_panel_swap_xy/mirror` bên LCD.
  - Nếu cần chính xác hơn (panel lệch hoặc xoay nhẹ), dùng affine 3 điểm.
- Mirror tính theo `x_max`, nên nếu để x_max = 4095 mà đã map về pixel thì mirror sẽ sai.

### Gaps
- Chưa có số đo raw cho đúng tấm MSP2807 của STLab. TODO: đo bằng log.

## 4. Lỗi phần cứng hay gặp

### Takeaway
Các điểm cần kiểm:
- T_IRQ là open-drain với pull-up nội 50 kΩ trong chip. Pull-up nội ESP thêm vào vô hại.
- J1 chỉ được nối tắt khi VCC = 3,3 V.
- Viền hoặc khung ép lên film gây chạm thường trực, làm hỏng hiệu chuẩn hoặc làm z luôn cao.
- Lực tay trẻ nhỏ có thể dưới ngưỡng Z 400.

### Cited Findings
- PENIRQ có pull-up nội danh định 50 kΩ. Mức thấp chỉ được đảm bảo khi R(X+→Y−) < 21 kΩ. — [TSC2046 datasheet tr. 16](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- VCC của chip touch: 2,2–5,25 V (TSC2046 "2.2V TO 5.25V OPERATION"). Đặc tính điện đo ở 2,7–5,5 V. — [TSC2046 datasheet tr. 1, 3](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- MSP2807: VCC "3.3V~5V", IO 3,3 V TTL, T_IRQ "low level when touch is detected". LCDwiki không mô tả J1. — [LCDwiki MSP2807](http://www.lcdwiki.com/2.8inch_SPI_Module_ILI9341_SKU:MSP2807)
- J1 trên module 2,8" ILI9341/XPT2046: "When this jumper is open, the board runs VCC through a voltage regulator, and VCC is expected to be 5V". Đóng J1 thì bỏ qua regulator, VCC phải là 3,3 V. J1 "just controls the VCC pin, not the SPI pins". — [done.land 2.8" 320x240](https://done.land/components/humaninterface/display/tft/ili9341/2.8inch320x240/)
- Ý kiến trái chiều: một wiki LCKFB (trang 3,2") nói đóng J1 thì cấp 5 V. Các nguồn khác coi đó là sai. — [LCKFB 2.8" ILI9341](https://wiki.lckfb.com/en/coloreasyduino/module/screen/2-8-ili9341-touch-color-screen.html)
- Datasheet về nhiễu: nên đặt tụ lọc từ X+/X−/Y+/Y− xuống GND, nhưng phải chú ý "settling time of the touch screen, especially… at high data rates". — [TSC2046 datasheet tr. 20](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)
- Chip "XPT2046" có thể là clone HR2046 (issue #3). Tác giả driver: "I suspect it is a cloned version of the chip and may have some interesting quirks". — [atanisoft issue #3](https://github.com/atanisoft/esp_lcd_touch_xpt2046/issues/3)

### Inferences
- **An toàn điện:**
  - Nếu J1 đã nối tắt mà cấp VCC 5 V thì có nguy cơ hỏng module.
  - Nếu J1 hở mà cấp 3,3 V thì sau regulator còn dưới 3 V. Theo các nguồn cộng đồng, màn có thể vẫn chạy nhưng tối. Chip touch vẫn trong dải 2,2 V nhưng có rủi ro sụt áp.
  - Logic luôn là 3,3 V, nên không cần chuyển mức với ESP32-S3.
- Khung in 3D ép viền cảm ứng sẽ làm z cao thường trực và tọa độ cố định một điểm. Nếu z vượt ngưỡng nhưng X/Y nằm ngoài 50..4046 thì lại báo 0 điểm. Cần chừa khe giữa vỏ và vùng film hoạt động. Tấm film không được chịu lực, chỉ đỡ ở viền kính hoặc PCB. Khe cụ thể: TODO theo bản CAD.
- Trẻ 2–5 tuổi bấm nhẹ có thể cho z dưới 400. Sau khi đo z thực tế, cân nhắc hạ `CONFIG_XPT2046_Z_THRESHOLD` xuống khoảng 150–250. Con số này là SUY ĐOÁN, chưa có nguồn. Đánh đổi: dễ có chạm ma hoặc kéo lệch khi nhả tay. Nút trên UI nên lớn, và nên debounce 2–3 mẫu.
- Clock: 2 MHz đúng bằng giới hạn đặc tả, trong khi driver khuyên 1 MHz. Hạ xuống 1 MHz (hoặc 500 kHz) cho thời gian lấy mẫu dài hơn, giúp giảm nhiễu trên clone.

### Gaps
- Không có nguồn cho lực chạm hoặc giá trị z của ngón tay trẻ trên film điện trở.
- Không xác minh được J1 trên đúng lô MSP2807 (LCDwiki không mô tả).

## 5. Chẩn đoán khuyến nghị: log gì để phân biệt nguyên nhân

### Takeaway
Bỏ cổng T_IRQ tạm thời. Log z1, z2, x, y raw và mức T_IRQ trước/sau mỗi lần đọc, cùng mã lỗi `esp_err_t`, mỗi 100–200 ms. Đối chiếu bảng triệu chứng dưới đây.

### Cited Findings
- Có thể bật log của driver bằng `esp_log_level_set("xpt2046", ESP_LOG_VERBOSE)`. Điểm chạm hiện ở mức D ("Touch point: %dx%d"), không chạm ở mức V. Lỗi SPI in ra "XPT2046 read error!", còn panel IO in ra "spi transmit (polling) … failed". `CONFIG_LCD_ENABLE_DEBUG_LOG` bật debug cho `lcd_panel.io.spi`. — [driver source](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c); [esp_lcd_panel_io_spi.c](https://github.com/espressif/esp-idf/blob/release/v5.4/components/esp_lcd/spi/esp_lcd_panel_io_spi.c)
- Đọc raw trực tiếp được bằng `esp_lcd_panel_io_rx_param(tp_io, 0xB0/0xC0/0xD0/0x90, buf, 2)`, giá trị là `((buf[0]<<8)|buf[1])>>3` (cùng cách driver làm). Lệnh 0xB0/0xC0/0xD0/0x90 có PD = 00, tức PENIRQ bật lại sau đo. — [driver source L159-165, L37-49](https://github.com/atanisoft/esp_lcd_touch_xpt2046/blob/main/esp_lcd_touch_xpt2046.c); [TSC2046 bảng 5](https://www.ti.com/lit/ds/symlink/tsc2046.pdf)

### Inferences
Bảng phân biệt (suy ra từ code + datasheet ở trên):

| Triệu chứng trong log | Nguyên nhân khả dĩ | Sửa |
|---|---|---|
| Có chạm: `point_cnt = 1`, z > 400, x/y thay đổi theo ngón tay, nhưng T_IRQ luôn = 1 | PENIRQ bị tắt (PD0 = 1, mặc định) | Bỏ cổng T_IRQ, hoặc bật `XPT2046_INTERRUPT_MODE` + `int_gpio_num = 18` |
| z1 = z2 = 0, x = y = 0 mọi lúc | MISO không cấu hình, dây T_DO hở, hoặc MISO bị kéo xuống | `miso_io_num = 13`, kiểm dây T_DO→GPIO13 |
| z1 = z2 = x = y = 8191 (raw 0xFFFF) | MISO thả nổi hoặc kéo lên, T_CS sai chân, chip không có nguồn | Kiểm T_CS (GPIO17) lên chân 11 của module, VCC, GND |
| Giá trị nhảy lung tung khi LCD đang vẽ | SDO của LCD cũng nối MISO, hoặc nhiễu | Tháo SDO khỏi MISO, hạ clock touch xuống 1 MHz |
| z cao và x/y cố định khi **không** chạm | Khung hoặc viền ép film | Nới vỏ, kiểm khi module nằm ngoài vỏ |
| z tăng khi bấm mạnh bằng bút, nhưng ngón bé bấm không qua 400 | Ngưỡng Z quá cao với lực trẻ | Hạ `XPT2046_Z_THRESHOLD`, thêm debounce |
| `read_data` trả lỗi (≠ ESP_OK) | Lỗi SPI hoặc bus (hiếm) | Xem log `lcd_panel.io.spi` |
| Driver có điểm nhưng app/LVGL không nhận | Hai nơi gọi `get_data` (get_xy xóa dữ liệu), hoặc indev chưa đăng ký | Chỉ một consumer: `read_cb` của LVGL indev gọi `read_data` + `get_data` |
| T_IRQ = 0 khi chạm (ở INTERRUPT_MODE) nhưng = 0 cả khi không chạm | Đọc T_IRQ trong lúc đang đo X/Y/Z (PENIRQ bị kéo thấp) | Đọc T_IRQ chỉ sau khi SPI xong, hoặc để driver tự kiểm |

Đoạn log gợi ý, chạy trong task LVGL hoặc task riêng, không chạy trong esp_timer:

```c
int irq_before = gpio_get_level(GPIO_NUM_18);
esp_err_t e = esp_lcd_touch_read_data(tp);
int irq_after = gpio_get_level(GPIO_NUM_18);
esp_lcd_touch_point_data_t pt[1] = {0}; uint8_t n = 0;
esp_lcd_touch_get_data(tp, pt, &n, 1);
// raw phụ (PD=00 → bật lại PENIRQ):
uint8_t b[2]; uint16_t z1, z2, rx, ry;
esp_lcd_panel_io_rx_param(tp_io, 0xB0, b, 2); z1 = ((b[0]<<8)|b[1])>>3;
esp_lcd_panel_io_rx_param(tp_io, 0xC0, b, 2); z2 = ((b[0]<<8)|b[1])>>3;
esp_lcd_panel_io_rx_param(tp_io, 0xD0, b, 2); rx = ((b[0]<<8)|b[1])>>3;
esp_lcd_panel_io_rx_param(tp_io, 0x90, b, 2); ry = ((b[0]<<8)|b[1])>>3;
ESP_LOGI("TP", "err=%s n=%u x=%u y=%u s=%u | raw z1=%u z2=%u x=%u y=%u | irq %d->%d",
         esp_err_to_name(e), n, pt[0].x, pt[0].y, pt[0].strength, z1, z2, rx, ry, irq_before, irq_after);
```

- Thứ tự sửa khuyến nghị cho setup này, theo xác suất:
  1. Bỏ cổng T_IRQ, hoặc bật INTERRUPT_MODE kèm `int_gpio_num = 18`.
  2. Xác nhận `miso_io_num = 13` và dây T_DO.
  3. Chuyển việc đọc touch sang `read_cb` của LVGL indev, chỉ một consumer.
  4. Hạ clock touch xuống 1 MHz.
  5. Đo z của tay bé rồi chỉnh ngưỡng.
  6. Tắt CONVERT và hiệu chuẩn.

### Gaps
- Bảng triệu chứng là suy luận từ code và datasheet, chưa đối chiếu với log thật trên phần cứng STLab. TODO: chạy đoạn log và điền kết quả.
