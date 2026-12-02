# Phần cứng, nguồn, vỏ âm học và sản phẩm tương tự – Cú Bông (ESP32-S3)

Phạm vi: bổ sung cho `maker/english-teacher/reports/improvement-research-2026-11-30.md` (báo cáo đó đã có: thông số MAX98357A Rev 7, checklist nguồn ESP32-S3, Espressif Microphone Design Guidelines, INMP441 61 dBA, Moxie đóng cửa). Ghi chú này chỉ thêm phần mới hoặc đào sâu hơn. Truy cập nguồn 2026-12-02. Hiện trạng repo đọc từ `README.md`, `hardware/wiring-s3.md`, `server/runtime/boot.jsonl`.

Hiện trạng liên quan (từ repo, không phải nguồn web):
- `boot.jsonl` có 8 dòng: 4 `POWERON` + 4 `SW`, **không có `BROWNOUT`, `PANIC`, `PWR_GLITCH`**. Các dòng `POWERON` đều có `prev_uptime_s: 0`, `prev_min_heap: 0`, `rtc_valid: false` (bộ nhớ RTC bị mất).
- 2 × MAX98357A lấy 5 V qua bo ESP32-S3 clone (USB-C của bo), mỗi ampli 1 tụ hóa 1000 µF 16 V; GAIN để hở (9 dB). Màn ST7789 2,8" VCC 5 V, đèn nền PWM 40/25/8 %, trần 60 %.
- Nguồn hiện tại: "sạc máy tính", chưa rõ cục sạc USB-C hay cổng USB máy tính (README câu hỏi 3).

## 1. Reset/brownout khi cô nói: nguyên nhân và cách chẩn đoán

### Takeaway
Log chỉ có `POWERON` (RTC mất) chứ không có `BROWNOUT` → nhiều khả năng **nguồn 5 V sụp hẳn hoặc tụt rất nhanh** (cục sạc/sạc dự phòng/cổng USB cắt quá dòng, hoặc sụt áp trên cáp + diode của bo), chứ không phải bộ phát hiện brownout của chip bắt được. Tụ không phải nguyên nhân (Tuan đã loại) là hợp lý: tụ chỉ đỡ xung ngắn, không cứu được nguồn cắt hoặc nguồn yếu kéo dài cả câu nói. Cách sửa gốc: nguồn 5 V ≥ 3 A có xác nhận, tách đường 5 V ampli khỏi đường qua bo, hạ GAIN phần cứng.

### Cited Findings
- Ở cấp chip ESP32-S3, mã reset "chip power-on" và "chip brown-out" **trùng giá trị 0x01** (`RESET_REASON_CHIP_BROWN_OUT = 0x01 /* VDD voltage is not stable and resets the chip */`); có mã riêng `RESET_REASON_CORE_PWR_GLITCH = 0x17` — [NuttX esp32s3_reset_reasons.h](https://apache.googlesource.com/nuttx/+/06e5b661ed6b1d7480b9c30a27be502a08924bce/arch/xtensa/src/esp32s3/esp32s3_reset_reasons.h). Tức là `POWERON` **không loại trừ** sụt nguồn.
- Nhân viên Espressif trên diễn đàn: lý do reset `POWERON` "smells like a hardware issue"; lỗi phần mềm thường ra watchdog hoặc digital reset. Kéo chân EN xuống rồi lên cũng không phân biệt được với mất điện thật — [esp32.com p=140274/140394](https://esp32.com/viewtopic.php?p=140274).
- ESP-IDF có các lý do riêng `ESP_RST_BROWNOUT` và `ESP_RST_PWR_GLITCH` (đã dẫn ở báo cáo 2026-11-30) — [ESP-IDF misc system API](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/misc_system_api.html).
- Ngưỡng brownout: FAQ Espressif ghi dải **2,43–2,80 V**, chỉnh trong menuconfig — [ESP FAQ system](https://docs.espressif.com/projects/esp-faq/en/latest/software-framework/system.html). Bảng Kconfig (bản cho ESP32, bản sao Zephyr) ghi level 7 = "2.80V +/- 0.05" và nói các mức chỉ là ước tính, khác nhau giữa từng chip — [Kconfig.system (mirror)](https://codex.ac6.fr/Zephyr/xref/hal_espressif-latest/components/esp_system/port/soc/esp32/Kconfig.system); **mâu thuẫn**: một người dùng ESP32-S2 cho rằng level 7 ≈ 2,44 V — [esp32.com p=127533](https://esp32.com/viewtopic.php?p=127533). Không tìm được bảng chính thức riêng cho S3 (TODO).
- Một người dùng S3 hỏi đúng câu "why is it signaling POWERON instead of brownout?", không có câu trả lời rõ — [esp32.com p=118280](https://esp32.com/viewtopic.php?p=118280).
- Lý do reset có thể khác tùy đường USB: cùng sự kiện, cổng UART báo POWERON, cổng USB-Serial/JTAG báo `USB_UART_CHIP_RESET` — [esp32.com p=121972](https://esp32.com/viewtopic.php?p=121972).
- MAX98357A (đã dẫn 2026-11-30): VDD 2,5–5,5 V; 3,2 W vào 4 Ω @ 5 V ở THD+N 10 %; GAIN: GND = 12 dB, hở = 9 dB, VDD = 6 dB, VDD qua 100 kΩ = 3 dB; mạch mẫu 0,1 µF + 10 µF ở VDD — [datasheet MAX98357A](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf).
- ESP32-S3 schematic checklist: nguồn 3,3 V nên ≥ 500 mA, ≥ 10 µF ở lối vào; nguồn không ổn định thì thêm chip giám sát nguồn ngưỡng ~3,0 V — [Espressif HW design guidelines](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html).
- Mạch sạc dự phòng phổ biến (vd. IP5306: sạc 2,1 A, tăng áp 5 V 2,4 A) **tự vào standby khi tải nhẹ**, có bảo vệ nhiệt 125 °C (trễ 40 °C) — [IP5306 datasheet (electrokit)](https://electrokit.com/upload/quick/12/91/662c_IP5306.pdf). Ngưỡng tải nhẹ và thời gian tự tắt: chưa xác nhận (TODO, đọc bản đúng revision).
- Board xiaozhi trong repo cộng đồng: các bo có pin dùng `power_manager.h` riêng (alientek box0/box2/box3, chd box), `AdcBatteryMonitor` (đọc pin qua cầu chia ADC + chân báo sạc) và `axp2101` (PMIC) trong `main/boards/common/` — mã nguồn ghim `claude-workspace/community/78-xiaozhi-esp32` (chỉ đọc). Tài liệu `docs/custom-board_zh.md` mục "3. 电源管理" nói một số bo dùng chip quản lý nguồn.

### Inferences
- **Ước lượng dòng (chưa đo, TODO đo thật):** 3,2 W vào 4 Ω → ~3,6 V RMS, ~0,9 A RMS ở loa. Phía nguồn 5 V, với hiệu suất class-D giả định ~85–90 % (TODO lấy số hiệu suất 4 Ω/5 V từ datasheet), mỗi ampli kéo ~0,7 A trung bình khi phát sine hết công suất; **2 ampli ~1,4 A**, đỉnh tức thời cao hơn. Cộng ESP32-S3 khi Wi-Fi phát (TODO: số đỉnh trong datasheet ESP32-S3) và đèn nền màn (TODO đo) → tổng có thể vượt 1,5–2 A. Giọng nói có hệ số đỉnh cao nên dòng trung bình thấp hơn nhiều, nhưng **đỉnh** mới làm nguồn cắt.
- **Chuỗi sụt áp nghi ngờ:** cục sạc → cáp USB (dây nguồn mảnh) → diode chống ngược / cầu chì trên bo clone (TODO kiểm có không, mã gì) → LDO 3,3 V. Mỗi nấc ăn vài trăm mV khi dòng 1,5 A. MAX98357A vẫn chạy tới 2,5 V nhưng LDO 3,3 V của bo cần 5 V đủ cao (dropout TODO).
- **Phân biệt 3 kịch bản bằng log sẵn có:**
  1. `POWERON` + `rtc_valid: false` + `prev_uptime_s: 0` → mất nguồn hoàn toàn (nguồn cắt OCP, cáp lỏng, hoặc sụt dưới ngưỡng POR). Đây đúng là thứ log đang có.
  2. `BROWNOUT` → sụt chậm qua ngưỡng 2,43–2,80 V nhưng không mất hẳn.
  3. `PANIC`/`TASK_WDT` → lỗi phần mềm (vd. màn/LVGL).
- **Thử nghiệm rẻ, theo thứ tự (mỗi bước đổi 1 biến):**
  1. Xác nhận nguồn: cục sạc USB-C có nhãn ≥ 5 V 3 A + cáp ngắn ≤ 1 m loại tốt. Không dùng cổng USB máy tính (USB 2.0 thường 0,5 A) hay sạc dự phòng (tự tắt/OCP).
  2. Phát nhạc to 10 phút với **1 ampli rút VIN** → còn reset không. Rồi **GAIN → VDD (6 dB)** hoặc hạ trần âm lượng 50 → còn reset không. Giảm 3 dB ≈ giảm một nửa công suất đỉnh.
  3. Đo 5 V tại chân VIN ampli và 3V3 bằng đồng hồ min-hold (hoặc oscilloscope nếu có) lúc cô nói.
  4. Cấp 5 V cho 2 ampli **trực tiếp từ nguồn** (đầu vào trước diode/cầu chì của bo, hoặc module USB-C breakout riêng), GND chung một điểm. Thêm 10 µF + 0,1 µF gốm sát VDD mỗi ampli (theo mạch mẫu datasheet).
  5. Nếu vẫn reset khi nguồn tốt → nghi chân EN (nhiễu, RC trên bo clone) hoặc lỗi phần mềm: bật log panic qua UART, ghi `esp_reset_reason()` + số lần reset trong RTC.
- Giữ brownout detector bật ở mức cao nhất (level 7) là đúng: chip reset sạch thay vì chạy sai ở điện áp thấp.

### Gaps
- Không tìm được bảng ngưỡng brownout chính thức riêng cho ESP32-S3 (link Kconfig S3 trên GitHub trả 404; trang Kconfig reference quá dài, bị cắt).
- Bo clone N16R8 2 USB-C: không có schematic → chưa biết có diode/cầu chì/polyfuse trên 5 V, LDO mã gì, dropout bao nhiêu (TODO: soi bằng kính lúp, đọc mã chip, đo sụt áp diode).
- Không có nguồn xiaozhi chính thức nói về dòng đỉnh hoặc reset khi phát loa trên bo breadboard MAX98357A.
- Số đỉnh dòng Wi-Fi TX của ESP32-S3 chưa trích từ datasheet (TODO).

## 2. Âm học vỏ PETG: hốc loa, giảm chấn, vị trí mic, ron

### Takeaway
Với loa Ø52 4 Ω 3 W trong vỏ in, lợi lớn nhất cho AEC là **cách ly mic khỏi hốc loa** (hốc loa kín riêng, mic có ron ép kín, mic quay 90° so với trục loa, xa nhất có thể), sau đó mới tới chất lượng bass. Hốc kín nhỏ có nhồi bông dễ làm và ít rung vỏ hơn hốc có lỗ thông. Thể tích hốc phải tính từ thông số Thiele-Small của loa (chưa có → TODO đo/hỏi người bán).

### Cited Findings
- Espressif (bản ESP32): mic phải đặt xa loa và các vật gây ồn/rung, và **được cách ly, đệm bằng miếng cao su khỏi hốc âm của loa** — [Espressif Microphone Design Guidelines (ESP32)](https://docs.espressif.com/projects/esp-sr/en/latest/esp32/audio_front_end/Espressif_Microphone_Design_Guidelines.html).
- Espressif (bản P4/S3): giữa mic và vỏ phải có ống silicone hoặc xốp để kín và giảm chấn, **lắp có độ dôi (interference fit)**; lỗ mic > 1 mm, đường âm ngắn, hốc nhỏ, cộng hưởng > 9 kHz, sâu/đường kính < 2:1, vỏ dày khuyến nghị 1 mm, có lưới chống bụi; ở âm lượng tối đa mic thu ≤ 102 dB @ 1 kHz và tín hiệu ref không được bão hòa — [ESP32-P4 bản Trung](https://docs.espressif.com/projects/esp-sr/zh_CN/latest/esp32p4/audio_front_end/Espressif_Microphone_Design_Guidelines.html), [ESP32-S3](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/Espressif_Microphone_Design_Guidelines.html).
- Microchip (hãng khác, tham khảo): AEC tốt hơn khi **tối đa khoảng cách âm học giữa loa và mic**, mic nên **quay 90° so với loa** bất cứ khi nào có thể — [Microchip AEC guide](https://onlinedocs.microchip.com/oxy/GUID-8A8101C4-6FEF-463A-8D5E-D83C5A884302-en-US-1/GUID-C6D89004-D704-419D-A096-0A97AEF2E801.html).
- Hốc kín cho loa nhỏ full-range: ví dụ một mid/tweeter Fs ~160 Hz, Qts thấp → tính ra ~55 cc nội tích, và loại này không xuống được bass thật; một người khác dùng box calculator ra Vab 0,12 L cho loa full-range tí hon. Kết luận của thread: cần thông số Thiele-Small để tính — [diyAudio: tiny ported fullrange](https://www.diyaudio.com/community/threads/tiny-1-ported-fullrange-project-seeking-wisdom.343167).
- Người làm hộp in 3D nhồi polyfill (bông gòn) vào hốc; PLA cứng, dùng tốt cho hốc kín; nơi nóng thì PETG-GF; một hộp Markaudio in PETG-CF vì ít cong vênh, dùng TPU infill 100 % làm ron bên — cùng nguồn trên và [Printables Pluvia 7.2 HD](https://www.printables.com/model/955127-markaudio-pluvia-72-hd-enclosure).
- Lớp giảm rung trong vách in: có người dán butyl + nhôm trong vách PLA, báo hộp "dead silent"; TPU bám PETG tốt hơn PLA nếu muốn in vách nhiều lớp — [diyAudio: TPU damping layer](https://www.diyaudio.com/community/threads/3d-printed-enclosures-using-tpu-as-a-damping-layer.436093/).
- ESP32-S3-BOX-3 (sản phẩm tham chiếu của Espressif): 2 mic số qua codec ES7210 (có kênh ref phần cứng), loa qua codec ES8311; tài liệu cửa hàng lưu ý **miếng dán màn hình có thể chặn mic**, phải gỡ trước khi dùng giọng nói — [Pimoroni ESP32-S3-BOX-3](https://shop.pimoroni.com/en-us/products/espressif-esp32-s3-box-3), [CNX Software](https://www.cnx-software.com/2023/09/01/esp32-s3-box-3-devkit-comes-with-2-4-inch-display-dual-microphone-pcie-expansion-connector/?amp=1&noamp=mobile).

### Inferences
- Vỏ v3 hiện: loa ở 2 sườn quay ngang (H0), mic ở trán nghiêng 45°, ron xốp 1,2 mm. Hướng đúng (mic không cùng trục loa). Cần thêm: **mỗi loa một hốc kín riêng** (vách ngăn giữa hốc loa và khoang chứa bo/mic), không để khoang chung thông với mic; lỗ luồn dây loa bịt keo nóng/silicone.
- Vách PETG 1,6–2 mm in dễ rung ở tần số giữa; nhồi bông gòn polyester lỏng vào hốc loa và dán băng xốp/butyl mỏng lên mặt trong vách lớn là cách rẻ. Không nhồi chạm màng loa.
- Không làm lỗ thông (port) cho loa Ø52 trong vỏ đồ chơi: port tăng bass nhưng tăng rung + ồn gió + lọt âm vào khoang mic; giọng cô chủ yếu 200 Hz–4 kHz.
- Thể tích hốc gợi ý ban đầu (chưa có T/S): giữ hốc kín trong khoảng **~50–150 cm³ mỗi loa** theo các ví dụ trên, rồi đo/nghe. TODO: đo Fs của loa (hoặc hỏi người bán) trước khi chốt.
- Thử kín mic theo Espressif (bịt lỗ bằng đất nặn, phát ồn trắng 90 dB ở 0,5 m, phải giảm ≥ 25 dB) là phép gate nên thêm cho vỏ v3 (đã gợi ý 2026-11-30); thêm phép thử thứ hai: phát cô nói ở âm lượng trần, đo mức đỉnh mic (dBFS) trong `mic.jsonl` trước/sau khi bịt hốc loa.

### Gaps
- Không có thông số Thiele-Small (Fs, Qts, Vas) của loa Ø52 × 26 mm 4 Ω 3 W đang dùng → không tính được thể tích hốc chính xác.
- Không tìm được nguồn sơ cấp về khoảng cách tối thiểu mic–loa (mm) cho AEC của ESP-SR.
- Không có số liệu đo cụ thể ảnh hưởng của PETG vs PLA lên rung vỏ ở loa 3 W.

## 3. Pin Li-ion cho đồ chơi trẻ em: lựa chọn, mạch, tiêu chuẩn, nhiệt

### Takeaway
Nếu chuyển sang pin, dùng **1 cell Li-ion có mạch bảo vệ** (hoặc pack có BMS) + IC sạc/tăng áp 5 V chịu **≥ 2–3 A đỉnh** (loại power-bank SoC) hoặc PMIC kiểu AXP2101 như các bo xiaozhi; pin nằm trong **ngăn bắt vít**, cổng sạc USB-C, và chỉ sạc khi có người lớn. Về pháp lý, đồ chơi điện tại Việt Nam theo QCVN 3:2019/BKHCN, phần điện dẫn chiếu IEC 62115 (TCVN 11332:2016 ≡ IEC 62115:2011); IEC 62115 đã có AMD1:2025 bổ sung về công nghệ pin mới.

### Cited Findings
- IEC 62115:2017+AMD1:2025: yêu cầu an toàn cho **đồ chơi có ít nhất một chức năng phụ thuộc điện**, dành cho trẻ dưới 14 tuổi; AMD1 phát hành 21/10/2025 — [IEC webstore](https://webstore.iec.ch/en/publication/110188), [iTeh AMD1:2025](https://standards.iteh.ai/catalog/standards/iec/f68f9579-6087-473e-a1a1-7edee21517e6/iec-62115-2017-amd1-2025). Theo tóm tắt (iTeh), AMD1 đề cập công nghệ pin mới, sửa phương pháp thử, cập nhật ghi nhãn/hướng dẫn và làm rõ các thuật ngữ "battery box", "detachable battery", "separable battery", "cell".
- EN IEC 62115:2020 (+A11:2020): thay đổi tập trung vào pin và ghi nhãn, thêm cảnh báo pin cúc áo, yêu cầu tiếp cận ngăn pin chặt hơn — [TÜV SÜD](https://www.tuvsud.com/en-gb/e-ssentials-newsletter/consumer-products-and-retail-essentials/e-ssentials-5-2020/eu-cenelec-updates-electric-toys-safety-standard-en-iec-62115-to-2020-version), [Intertek](https://www.intertek.com/products-retail/insight-bulletins/2020/new-electric-toys-safety-standard-published/), [TÜV Rheinland PDF](https://tuv.com/content-media-files/master-content/rs/Attachments%5C2286_Customer%20Information%202021-04_EN%20IEC%2062115%20Version%202020.pdf).
- Việt Nam: **QCVN 3:2019/BKHCN** (Thông tư 09/2019/TT-BKHCN), hiệu lực 31/12/2019, yêu cầu Mục 2 bắt buộc từ 01/01/2021 — [thuvienphapluat QCVN 3:2019](https://thuvienphapluat.vn/TCVN/Cong-nghiep/QCVN-3-2019-BKHCN-An-toan-do-choi-tre-em-918428.aspx), [SGS](https://www.sgs.com/en/news/2019/12/safeguards-18419-vietnam-announces-new-technical-regulatioon-for-toy-safety). Phần điện: **TCVN 11332:2016 (tương đương IEC 62115:2011)** — [TCVN 11332:2016](https://thuvienphapluat.vn/TCVN/Dien-dien-tu/TCVN-11332-2016-Do-choi-su-dung-dien-An-toan-917849.aspx). Cơ lý/cháy/thôi nhiễm theo bộ TCVN 6238 (ISO 8124) — [TCVN 6238-1:2011](https://thuvienphapluat.vn/TCVN/Cong-nghiep/TCVN-6238-1-2011-do-choi-tre-em-an-toan-lien-quan-den-tinh-chat-co-ly-907643.aspx). Luatvietnam ghi Thông tư 09/2019 đã được sửa đổi bởi **07/2024/TT-BKHCN và 04/2026/TT-BKHCN** — [luatvietnam](https://luatvietnam.vn/khoa-hoc/thong-tu-09-2019-tt-bkhcn-quy-chuan-ky-thuat-quoc-gia-ve-an-toan-do-choi-tre-em-178552-d1.html) (chưa đọc nội dung sửa đổi).
- Espressif ESP32-S3-Korvo-2: pin Li-ion dùng với bo phải **có mạch bảo vệ tích hợp** — [Korvo-2 user guide](https://docs.espressif.com/projects/esp-adf/en/latest/multimedia-boards/dev-boards/user-guide-esp32-s3-korvo-2.html).
- ESP32-S3-BOX-3 bản gốc không có pin; pin 18650 nằm ở đế phụ kiện BOX-3-SENSOR — [CNX Software](https://www.cnx-software.com/2023/09/01/esp32-s3-box-3-devkit-comes-with-2-4-inch-display-dual-microphone-pcie-expansion-connector/?amp=1&noamp=mobile).
- IP5306: sạc 2,1 A + tăng áp 5 V 2,4 A, tự standby khi tải nhẹ, ngắt nhiệt 125 °C — [IP5306 datasheet](https://electrokit.com/upload/quick/12/91/662c_IP5306.pdf). Miko 3 (sản phẩm thương mại) công bố sạc 2–3 h, dùng tới 8 h (manual) hoặc 5 h chơi liên tục (bán lẻ) — xem mục 5.

### Inferences
- **Rủi ro an toàn (nêu trước):** Li-ion bị đâm thủng, đoản mạch, sạc quá áp hoặc nóng > 60 °C có thể phồng, cháy. Trẻ 2–5 tuổi có thể cắn/ném máy → pin phải trong ngăn vít, không tháo được bằng tay, có vách ngăn với loa (nam châm) và ampli (nóng). Không dùng cell không rõ nguồn hoặc cell gỡ từ thiết bị cũ. Sạc chỉ khi người lớn có mặt, không sạc qua đêm trong phòng bé.
- Kiến trúc gợi ý (theo thứ tự khuyến nghị):
  1. **Module power-bank SoC (kiểu IP5306) + 1 cell 18650/LiPo có bảo vệ**: rẻ, sẵn hàng, 5 V 2,4 A. Đánh đổi: tự tắt khi tải nhẹ (máy ngủ có thể bị cắt nguồn — cần bản I2C hoặc giữ tải tối thiểu, TODO kiểm), bảo vệ quá dòng đỉnh có thể chính là thứ gây reset khi loa to.
  2. **PMIC AXP2101** (đã có driver `axp2101.cc` trong xiaozhi): quản lý sạc, đo pin, nhiều rail. Đánh đổi: phải làm PCB riêng, khó hàn tay.
  3. **Bỏ tăng áp, cấp ampli thẳng từ pin 3,0–4,2 V** (MAX98357A chạy 2,5–5,5 V) + buck-boost 3,3 V cho ESP32: hiệu suất cao, ít đỉnh dòng qua tăng áp. Đánh đổi: công suất loa giảm theo bình phương điện áp (ở 3,7 V còn ~55 % so với 5 V, tính từ P ∝ V²), âm lượng thay đổi theo mức pin.
- Ngăn pin cách xa ampli và đế màn; vỏ PETG chịu nhiệt khoảng ~70–80 °C (TODO tra HDT Bambu PETG Basic) nên không đặt pin sát nguồn nhiệt.
- Dung lượng: tải trung bình (ESP32 Wi-Fi + màn + loa nói) TODO đo bằng USB meter trước khi chọn cell.

### Gaps
- Không đọc được nguyên văn điều khoản pin Li-ion trong IEC 62115:2017+AMD1:2025 (tài liệu trả phí) → không trích số điều, nhiệt độ bề mặt cho phép, phép thử rơi/đoản mạch.
- Chưa đọc nội dung Thông tư 07/2024 và 04/2026 sửa QCVN 3:2019; chưa biết TCVN có bản mới tương đương IEC 62115:2017/2025 chưa.
- Không có số liệu dòng tiêu thụ thực của Cú Bông để tính dung lượng cell.

## 4. Mắt nhân vật trên màn 2,8": hoạt hình, sự chú ý, độ sáng

### Takeaway
Bài học từ Anki (Cozmo/Vector) và Moxie: **mắt là nơi diễn ra cuộc hội thoại**, nên mắt đơn giản, không chi tiết thừa, đổi **hình dạng** để biểu cảm (mắt cười nén thành khe), chuyển động mắt có nhịp (liếc nhanh = đang nghĩ, chậm = suy ngẫm). Firmware `OwlEyesDisplay` hiện đi đúng hướng; nên thêm liếc/saccade có nhịp và trạng thái "đang nghĩ" rõ ràng, giữ độ sáng thấp.

### Cited Findings
- Moxie: Embodied chọn **mặt chiếu cong 3D thay vì màn phẳng**, vì lo ngại tác hại thời lượng màn hình ở trẻ; mặt cong cần cho "eye contact thật"; người thiết kế nói "the eyes and the face are where the conversation happens"; mắt theo dõi trẻ khi trẻ di chuyển; mặt cố ý **không có chi tiết như nếp nhăn, bóng** để dễ biểu cảm quan tâm/lo lắng — [Robot Report](https://www.therobotreport.com/moxie-social-robot-embodied-designed-help-children-learn/), [Wallpaper (Yves Béhar)](https://www.wallpaper.com/technology/yves-behar-designs-robot-moxie), [Robot Report – lowest price](https://www.therobotreport.com/how-embodied-brought-moxie-to-market-at-the-lowest-price-possible/).
- Cozmo ban đầu có con ngươi (giúp người biết robot nhìn đâu), sau bỏ; mắt không con ngươi **đổi hình dạng** theo tâm trạng, vui thì nén thành khe; trẻ mô tả Cozmo có "mắt bối rối, mắt giận, mắt vui" — [Design News](https://www.designnews.com/testing-measurement/from-cozmo-to-vector-how-anki-designs-robots-with-emotional-intelligence), [Cozmo design guide](https://randym32.github.io/Anki.Vector.Documentation/guides/Cozmo%20design%20guide.html).
- Anki storyboard và thử hoạt hình như nhân vật phim; tham chiếu sách rigging mắt của Jason Osipa và bài saccade của Keith Lango: **liếc nhanh liên tiếp = suy nghĩ dồn dập/cảm xúc mạnh, liếc chậm = suy ngẫm**; ưu tiên số 1 là làm nổi tính cách nhân vật; phản ứng khi vuốt ve của Vector lấy tham chiếu **cú hoang** — [Vector character design guide](https://randym32.github.io/Anki.Vector.Documentation/guides/Vector%20character%20design%20guide.html).
- Tài sản hoạt hình Vector đã mở để chỉnh/tạo hoạt hình mắt mới — [digital-dream-labs/vector-animations-build](https://github.com/digital-dream-labs/vector-animations-build).
- Nghiên cứu 2025 (arXiv): thiết kế mắt/mặt ảnh hưởng mạnh tới cảm nhận; trong thử nghiệm của họ, nhóm robot **mắt tĩnh có tỉ lệ hoàn thành nhiệm vụ cao nhất** → mắt động không phải lúc nào cũng giúp — [arXiv 2506.16643](https://arxiv.org/pdf/2506.16643v1).
- Khuyến nghị thời lượng màn hình (đã dẫn 2026-11-30): AAP trẻ 2–5 tuổi ≤ 1 h/ngày nội dung chất lượng, có người lớn cùng — [AAP 2016](https://publications.aap.org/pediatrics/article/138/5/e20162591/60503/Media-and-Young-Minds).

### Inferences
- Cú Bông là con cú → tham chiếu cú thật của Anki rất hợp: mắt to tròn, chớp chậm, nghiêng đầu (giả bằng nghiêng hình mắt).
- Trạng thái nên rõ cho bé 2–5 tuổi (không biết đọc): Nghe (mắt mở to, nhìn thẳng), Nghĩ/chờ máy chủ (liếc lên-trái nhanh vài lần), Nói (mắt nheo nhẹ nhịp theo câu), Khen (mắt cười khe). Mắt **tĩnh khi bé đang làm bài** (theo arXiv 2025) để không giành sự chú ý.
- Độ sáng: giữ trần 60 % hiện có; chế độ ban đêm thấp hơn. Mắt động liên tục làm màn "hút" mắt bé như video → giảm chuyển động khi không tương tác, cho mắt ngủ sau vài chục giây im lặng (đã có trạng thái Ngủ).
- Moxie dùng mặt cong chiếu hậu vì "screen time": với Cú Bông, có thể làm **tấm khuếch tán mờ/viền tròn** trước màn để mắt trông như mắt cú, bớt cảm giác "tablet" (TODO: thử ảnh hưởng cảm ứng và độ sáng).

### Gaps
- Không tìm được nghiên cứu có số liệu về tần số chớp mắt, màu sắc, độ sáng tối ưu cho mắt robot với trẻ 2–5 tuổi.
- Không tìm được tài liệu thiết kế công khai của EMO (Living.ai) hay các đồ chơi xiaozhi thương mại.
- Chưa có tiêu chuẩn độ sáng/ánh sáng xanh cho màn đồ chơi trẻ em (TODO).

## 5. Sản phẩm tương tự: làm tốt gì, bài học cho Cú Bông

### Takeaway
Sản phẩm thương mại (Miko 3, Moxie) dùng màn lớn hơn (4–4,5"), pin 5–8 h, camera, và phụ thuộc đám mây; Moxie chết khi máy chủ tắt (30/01/2025) và chỉ sống lại nhờ OpenMoxie cho máy đã cập nhật kịp. Espressif ESP32-S3-BOX-3 là tham chiếu phần cứng mở gần nhất: 2 mic + codec có ref phần cứng, nguồn USB-C 5 V, pin ở đế phụ kiện. Bài học: **giữ máy chủ lab tự chủ (đã đúng), thêm chế độ offline tối thiểu, và nếu làm bản sau thì dùng codec có kênh ref phần cứng**.

### Cited Findings
- **Miko 3:** màn 4,46" 1280 × 720 (bán lẻ) hoặc 4" IPS (manual) — **mâu thuẫn**; camera góc rộng 720p; pin: 12 h chờ / 5 h chơi (bán lẻ), tới 8 h, sạc 2–3 h (manual), 6–7 h, sạc 4 h với adapter 15 W (listing khác) — **mâu thuẫn**; 32 GB + microSD; ~160 × 140 × 220 mm (6,3 × 5,5 × 8,67 in), ~0,9 kg (2 lbs); Wi-Fi + Bluetooth — [Miko help: Tech specs](https://help.miko.ai/hc/en-us/articles/5592461075869-What-Are-Miko-3-Tech-Specs), [Miko 3 manual (manuals.plus)](https://manuals.plus/miko/miko-3-ai-powered-smart-robot-user-manual), [Wellbots](https://www.wellbots.com/products/miko-3-ai-powered-robot-for-kids).
- **Moxie (Embodied):** công ty đóng cửa, **máy chủ tắt 30/01/2025**; OpenMoxie cho chạy bằng máy chủ cục bộ nhưng chỉ với máy đã cài OTA **24.10.803** trước khi tắt; email hướng dẫn gửi 30/12/2024 — [PIRG](https://pirg.org/articles/moxie-robot-open-source/), [Popular Science](https://www.popsci.com/technology/moxie-robot-offline/). Bình luận: hệ thống đóng thì số phận gắn chặt với công ty — [Six Degrees of Robotics](https://sixdegreesofrobotics.substack.com/p/what-happens-when-robots-die-the?open=false). Thiết kế: đơn giản hóa cơ cấu vì giá và độ bền — [Robot Report](https://www.therobotreport.com/how-embodied-brought-moxie-to-market-at-the-lowest-price-possible/).
- **Anki Cozmo/Vector:** đội hoạt hình gốc Pixar/DreamWorks; mắt là phần biểu cảm chính (xem mục 4) — [Fortune 2016](https://fortune.com/2016/06/27/anki-pixar-dreamworks-robot-games/).
- **ESP32-S3-BOX-3:** màn 2,4", 2 mic (ES7210), loa (ES8311), USB-C 5 V cấp nguồn + nạp/debug, nút tắt mic có LED, phần cứng mở (schematic, PCB, vỏ 3D trên GitHub); pin 18650 ở đế BOX-3-SENSOR — [Espressif BOX-3](https://www.espressif.com/en/dev-board/esp32-s3-box-3-en), [CNX Software](https://www.cnx-software.com/2023/09/01/esp32-s3-box-3-devkit-comes-with-2-4-inch-display-dual-microphone-pcie-expansion-connector/?amp=1&noamp=mobile), [Zephyr board doc](https://nrfconnectdocs.nordicsemi.com/ncs/latest/zephyr/boards/espressif/esp32s3_box3/doc/index.html).
- **Bo xiaozhi cộng đồng có pin:** alientek atk-dnesp32s3-box0/box2/box3, chd-esp32s3-box (có `power_manager.h`), driver PMIC `axp2101` và `AdcBatteryMonitor` dùng chung; tool MCP `self.get_device_status` trả âm lượng, màn, **pin**, mạng — mã ghim `community/78-xiaozhi-esp32` (`main/boards/*`, `docs/mcp-usage.md` dòng 104). Bo xiaozhi có màn 2,8" cùng cỡ: `freenove-esp32s3-display-2.8-lcd` (TODO đọc config để so).

### Inferences
- Cú Bông khác Miko/Moxie ở chỗ **máy chủ do STLab tự chạy** → tránh được rủi ro kiểu Moxie, nhưng vẫn phụ thuộc Gemini. Giữ khả năng đổi nhà cung cấp AI và chế độ offline phát bài mẫu (gợi ý 2026-11-30).
- Nút tắt mic vật lý có đèn (như BOX-3) là điểm tin cậy cho phụ huynh; Cú Bông có nút nói nhưng chưa có báo hiệu "mic đang tắt" rõ ràng (TODO cân nhắc trên màn).
- Báo pin qua `self.get_device_status` có sẵn ở upstream: khi làm bản pin chỉ cần bật `AdcBatteryMonitor` (cầu chia + 1 chân ADC), không phải viết mới.
- Bản phần cứng sau: cân nhắc codec có ADC ref phần cứng (kiểu ES8311/ES7210 như BOX-3) thay vì INMP441 + MAX98357A + ref phần mềm — đổi lại nhiều công sức hàn/PCB.

### Gaps
- Không tìm được nguồn chính chủ về Roybi, các đồ chơi thương mại chạy xiaozhi, thiết bị trẻ em Google/Amazon (Echo Dot Kids) trong lượt tìm này — chưa có dữ liệu để so.
- Thông số Miko 3 mâu thuẫn giữa các nguồn; trang help chính chủ không ghi đủ số.
- Không có thông tin công khai về mạch nguồn/pin của Miko hay Moxie.
