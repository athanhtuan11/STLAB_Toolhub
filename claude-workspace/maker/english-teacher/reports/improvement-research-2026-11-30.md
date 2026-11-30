# Cú Bông (english-teacher): nên cải thiện gì – nghiên cứu 2026-11-30

Đây là báo cáo nghiên cứu, **chưa sửa code**. Mỗi ý có nguồn (truy cập 2026-11-30, trừ khi ghi khác). Chỗ nào chưa chắc thì ghi `TODO`.
Hiện trạng đối chiếu: firmware `2.5.2.16` (commit 25d48fd), cầu nối `server/live/bridge.py` (model mặc định `gemini-3.8-live`).

---

## 1. Tóm tắt: 10 đề xuất xếp theo ưu tiên (tác động ÷ công sức)

| # | Vấn đề hiện tại (trong repo) | Đề xuất | Nguồn | Công sức | Rủi ro |
|---|---|---|---|---|---|
| 1 | Bé đang dùng máy (có `server/data/consent.json`, giáo trình Seed), nhưng cầu nối gọi Gemini API, và chính `bridge.py` dòng 2 + `BANNER` ghi "CHI NGUOI LON THU NOI BO, KHONG CHO BE DUNG (dieu khoan Gemini API)". Nếu project chưa bật billing thì giọng bé đi vào **gói miễn phí**, mà gói này cho Google dùng dữ liệu để cải thiện sản phẩm và cho người duyệt đọc | **Ngay:** bật billing cho Cloud project của khóa API (gói trả phí thì Google không dùng prompt hoặc câu trả lời để huấn luyện). **Sau đó:** quyết định pháp lý dài hạn, vì điều khoản cấm dùng API trong dịch vụ "dành cho hoặc có khả năng được người dưới 18 tuổi truy cập", **dù có trả phí** | Gemini API Additional Terms (hiệu lực 2026-03-23); bảng giá Gemini | S (billing) / L (đổi nhà cung cấp) | Tốn tiền: ước khoảng 0,2 USD cho phiên 15 phút (xem mục 2.2). Đổi nhà cung cấp phải làm lại cầu nối |
| 2 | `live_config()` không có `session_resumption`, `context_window_compression`, cũng không xử lý `go_away` (grep cả `server/live` không ra). Trong khi đó `IDLE_S = 300` và từ 2026-11-08 "không giới hạn buổi" | Bật **context window compression** (sliding window) + **session resumption** (giữ handle mới nhất). Khi nhận GoAway thì mở kết nối mới bằng handle đó, bé không thấy bị ngắt | Live API session management + best practices | S–M | Phải thử phiên dài hơn 15 phút trên mạch thật. Nén có thể làm mất chi tiết đầu buổi, nên nhắc lại mục tiêu bài trong system instruction |
| 3 | Bo từng reset khoảng 2 s khi cô nói (memory 2026-11-29, nghi nguồn). `boot.jsonl` từ 2.5.2.12 có 7 lần khởi động: chỉ có `SW` (OTA) và `POWERON`, **không có `BROWNOUT` hay `PANIC`**. Brownout detector đang bật (`CONFIG_ESP_BROWNOUT_DET=y`, LVL 7). Ampli lấy 5 V qua bo (`wiring-s3.md` §5.2–5.4). Đã có tụ hóa 1000 µF nhưng chưa có tụ gốm 10 µF + 0,1 µF như mạch mẫu trong datasheet | (a) Hỏi Tuan: từ 2.5.2.12 còn reset không. Nếu `POWERON` xuất hiện mà không rút điện thì nhiều khả năng **nguồn USB tự ngắt** (cục sạc hoặc sạc dự phòng bảo vệ quá dòng), chứ không phải brownout của chip. (b) Đo 5 V và 3V3 bằng đồng hồ có min-hold khi phát to. (c) Cấp 5 V cho 2 ampli **trước** diode/cầu chì của bo, GND chung. Thêm 10 µF + 0,1 µF gốm sát VDD mỗi ampli. (d) Nếu cần giảm công suất đỉnh thì giảm GAIN bằng phần cứng (chân GAIN → VDD = 6 dB) thay vì chỉ hạ âm lượng số | Datasheet MAX98357A Rev 7; ESP32-S3 schematic checklist; ESP-IDF `esp_reset_reason_t` | S | Tụ hóa ngược cực có thể nổ. Kiểm cực trước khi cắm. Sửa nguồn thì phải tắt điện trước |
| 4 | AEC dùng tham chiếu phần mềm trên **2 I2S simplex khác đồng hồ** (`StlabLoopbackCodec : NoAudioCodecSimplex`, mic GPIO4/5, loa GPIO15/16). Trễ ref đo được 32–48 ms và phải tự dò lại (`STLAB_AEC_REF_DELAY_MS 45`, auto-lag). Hai đồng hồ riêng thì trễ có thể trôi | Thử **I2S duplex dùng chung BCLK/WS** cho INMP441 và MAX98357A (xiaozhi gốc có sẵn `NoAudioCodecDuplex`). Mic và ref khi đó cùng một đồng hồ, trễ cố định, AEC ổn định hơn. MAX98357A chấp nhận BCLK = 32, 48 hoặc 64 × LRCLK | `no_audio_codec.cc` của 78/xiaozhi-esp32 v2.5.2 (community, chỉ đọc); datasheet MAX98357A | M | Phải đi lại dây (WS/SCK chung) và đo lại vọng. TODO: kiểm khung bit INMP441 (64 SCK/WS) trên datasheet gốc |
| 5 | "Phân vùng assets không OTA được": hình Twemoji/phông phải nạp USB (README câu hỏi 5) | Dùng cơ chế có sẵn ở upstream: tool MCP `self.assets.set_download_url` (user-only) ghi NVS. Lần khởi động sau, `CheckAssetsVersion()` tự tải file assets qua HTTP. Cầu nối chỉ cần phục vụ file và gọi tool đó, giống `release.ps1` | `main/mcp_server.cc:319`, `main/application.cc:382–416` (78/xiaozhi-esp32 v2.5.2); release v2.6.0 #2411 | S–M | Tải dở dang khi mất điện thì assets hỏng. Cần trang báo lỗi + nạp lại. Phân vùng 8 MB tải chậm qua Wi-Fi |
| 6 | Chưa có giới hạn thời lượng mỗi ngày (2026-11-08 "không giới hạn buổi"). Máy giờ **có màn 2,8"** nên cũng tính là thời gian màn hình. Chưa có báo cáo cho phụ huynh | Đặt trần phút/ngày theo tuổi (gợi ý mặc định khoảng 15 phút/phiên, vừa khớp trần phiên Live, ≤ 1 h/ngày tổng màn hình). Thiết kế để **phụ huynh cùng chơi** (cô gợi ý phụ huynh hỏi lại bé). Trang `/curriculum` thêm "hôm nay bé học gì, nói được từ nào" | AAP "Media and Young Minds" (2016); WHO 2019 dưới 5 tuổi; Kuhl và cộng sự 2003 (PNAS); Roseberry và cộng sự 2014 | M | Bé và phụ huynh có thể thấy bị gò bó. Con số 15 phút là đề xuất, không phải chuẩn |
| 7 | Mic: hạ 16 bit bằng `>> STLAB_MIC_SHIFT` rồi **cắt cứng** (`std::clamp`). Đã đo clip 2–5 %, có lúc 38 % (config.h). AFE gốc tắt NS và AGC (`afe_audio_engine.cc` dòng 153, 178). INMP441 có SNR 61 dBA, dưới mức tối thiểu 62 dB Espressif khuyến nghị | Thay cắt cứng bằng **limiter mềm** (hoặc bật `agc_init` của AFE sau AEC). Làm phép thử kín mic của Espressif (bịt lỗ, giảm ≥ 25 dB). Lỗ mic ≥ 1 mm, sâu/đường kính < 2:1. Đổi mic khi có bản vỏ mới | Espressif Microphone Design Guidelines; ESP-SR AFE; TDK INMP441 | S (limiter) / M (thử kín) | Bật AGC có thể kéo tiếng vọng lên. Phải đo lại bằng voice-tuner |
| 8 | `speech_config.language_code = "vi-VN"` mặc định (`LANG_CODE`). Tài liệu nói model native audio "không nhận language code tường minh" | Kiểm log mở phiên. Nếu bị bỏ qua thì bỏ dòng này, khóa ngôn ngữ bằng system instruction (đã có `LANG_LOCK`). Ghi thêm: 3.8 **luôn bật proactive audio** (model có thể im khi cho rằng tiếng không nói với nó), nên khi "cô không trả lời bé" phải tính tới khả năng này | Live API capabilities | S | Thấp |
| 9 | Chế độ dự phòng xinnan (`run.py`, `stlab.config.yaml` TTS: EdgeTTS) | Kiểm lại: xinnan v0.9.8 ghi edge-tts bị Microsoft trả 403 từ 10/2026 nên mất tiếng. Nếu còn giữ chế độ dự phòng thì đổi TTS hoặc ghi rõ là đã hỏng | xinnan-tech/xiaozhi-esp32-server release v0.9.8 | S | Thấp |
| 10 | Firmware build `CONFIG_COMPILER_OPTIMIZATION_SIZE=y`, `LV_ATTRIBUTE_FAST_MEM_USE_IRAM` tắt. Màn chữ, karaoke và mắt chạy cùng AFE + Opus | Nếu màn giật hoặc AFE thiếu CPU: thử `COMPILER_OPTIMIZATION_PERF` (LVGL ghi nhanh hơn tới khoảng 30 %) + LVGL fast mem IRAM | LVGL tips & tricks (Espressif) | S | Ảnh firmware to hơn (kiểm còn vừa phân vùng app). IRAM có thể thiếu chỗ cho AFE |

**Thứ tự làm gợi ý:** #1 billing (hôm nay) → #3 hỏi và đo nguồn → #2 resumption → #5 assets OTA → #8, #9 dọn nhỏ → #7 → #4 (cần đi dây) → #6 (cần Tuan chốt sư phạm) → #10 khi có triệu chứng.

---

## 2. Chi tiết theo mảng

### 2.1 Upstream firmware và máy chủ

**78/xiaozhi-esp32**: sau v2.5.2 (11/10) chỉ có **v2.6.0 (13/11)** ([releases](https://github.com/78/xiaozhi-esp32/releases)). Những mục liên quan tới Cú Bông:
- #2367 "Report the reset reason in the device status": mình đã tự làm (`boot.jsonl`, 2.5.2.10), không cần lấy.
- #2411 "load local resources before starting the network" và #2408 "validate OTA URLs": nên xem khi làm đề xuất #5 (assets OTA).
- #2415 "Support MCP 2026-07-28 alongside legacy device tools": cầu nối tự viết, chưa cần.
- #2347 khuyến nghị nhánh ESP-IDF release/v6.1: đang dùng 6.1, khớp.
- Không có mục nào về NoAudioCodec, AFE hay AEC cho bo không codec. **Chưa cần nâng cả bản.** Nếu chép riêng từng mục thì làm qua `patches/`, không sửa `community/`.

**Sẵn có trong v2.5.2 nhưng chưa dùng** (đọc ở `community/78-xiaozhi-esp32`):
- `NoAudioCodecDuplex` (`main/audio/codecs/no_audio_codec.cc:19`): I2S dùng chung BCLK/WS cho mic và loa (đề xuất #4).
- `self.assets.set_download_url` (`main/mcp_server.cc:319`) + `Application::CheckAssetsVersion()` (`application.cc:382`): OTA phân vùng assets (đề xuất #5).
- AFE: `AFE_TYPE_FD`, `AEC_MODE_FD_LOW_COST`, `ns_init=false`, `agc_init=false` (`main/audio/engines/afe_audio_engine.cc:144–178`). Còn chỗ để thử NS/AGC (đề xuất #7).

**xinnan-tech/xiaozhi-esp32-server** ([releases](https://github.com/xinnan-tech/xiaozhi-esp32-server/releases)):
- v0.9.6 (24/7): thêm **AEC phía máy chủ**, giúp thiết bị 1 mic ngắt lời được. Mình đã có AEC trên bo + BargeGate. Chỉ đáng thử nếu cả #3 và #4 đều thất bại.
- v0.9.8 (23/10): sửa edge-tts bị 403 từ 10/2026 (đề xuất #9).

### 2.2 Gemini Live API

Nguồn: [models](https://aistudio.google.com/docs/models), [capabilities](https://aistudio.google.com/docs/live-api/capabilities), [session management](https://aistudio.google.com/docs/live-api/session-management), [best practices](https://aistudio.google.com/docs/live-api/best-practices), [pricing](https://aistudio.google.com/docs/pricing), [rate limits](https://aistudio.google.com/docs/rate-limits), [terms](https://aistudio.google.com/docs/terms).

| Điểm | Tài liệu nói | Bridge hiện tại | Việc cần làm |
|---|---|---|---|
| Model | `gemini-3.8-live` là model Live mặc định, không có thinking delay. `3.1-flash-live-preview` đã thành legacy | Đúng 3.8 | Giữ nguyên. Không chuyển sang `-extended-thinking` (thêm trễ) |
| Trần phiên | Audio-only **15 phút** nếu không nén. Mỗi kết nối **khoảng 10 phút**. Handle resumption còn hiệu lực **2 h**. Có GoAway kèm `timeLeft` | Chưa dùng resumption, nén hay GoAway | Đề xuất #2 |
| VAD | Khuyên `silence_duration_ms` 500–800 ms (mặc định khoảng 800). Có thể tắt VAD tự động và gửi `activity_start`/`activity_end` | 600 ms, start LOW, prefix 300 ms | Hợp lý. Có thể thêm phương án VAD tự quản (Silero đã có) nếu VAD server bị vọng kích hoạt |
| Gói âm thanh | Gửi 20–40 ms (buffer phía client 20–100 ms). Khi nhận `interrupted` phải bỏ ngay bộ đệm phát | 60 ms/khung (Opus của xiaozhi). Có xử lý `sc.interrupted` (dòng 1656) | 60 ms vẫn trong khoảng 20–100 ms. Không cần đổi trừ khi đo được trễ |
| Ngôn ngữ | Native audio tự chuyển ngôn ngữ, **không nhận language code tường minh**, khóa bằng system instruction | Gửi `language_code` vi-VN | Đề xuất #8 |
| Affective dialog | Chỉ có ở 2.5 Flash Live, **bị bỏ ở 3.8** | Không dùng | Không làm |
| Proactive audio | **Luôn bật ở 3.8**. Đặt false thì lỗi | – | Ghi nhận khi chẩn đoán lỗi "cô im" |
| Transcription | `custom_vocabulary` tối đa 1000 mục, khoảng 100 mục cho kết quả tốt nhất | Gửi tới 1000 (`asr_vocab()[:1000]`) | Rút còn khoảng 100: chỉ từ của buổi hiện tại + từ đáp lời, thay vì cả giáo trình |
| Prompt và tool | Khuyên prompt ngắn gọn, mỗi lần gọi 1 function là tốt nhất | Prompt khoảng 5,6 kB + 6 nhóm tool (bài, màn, âm lượng, nhạc, chat, tech) | Theo dõi tỉ lệ gọi tool sai. Cân nhắc chỉ khai tool màn khi màn bật |
| Giá | Free: miễn phí. Trả phí: audio vào **0,005 USD/phút**, audio ra **0,018 USD/phút** (dùng chung cho 3.8 và 3.1) | ? (TODO: kiểm project đã bật billing chưa) | Phiên 15 phút, cô nói khoảng một nửa thời gian: 15 × 0,005 + 7,5 × 0,018 ≈ **0,21 USD** (ước tính) |
| Dữ liệu | Free: Google dùng nội dung để cải thiện sản phẩm, người duyệt có thể đọc, "không gửi thông tin cá nhân vào gói miễn phí". Trả phí: không dùng để huấn luyện, chỉ lưu log có thời hạn để chống lạm dụng | Giọng bé + tên gọi trong prompt | Đề xuất #1 |
| Tuổi | "You must be 18 years of age or older… will not use the Services as part of a… service… directed towards or is likely to be accessed by individuals under the age of 18" (hiệu lực 2026-03-23) | Bé 2–5 tuổi dùng | Đề xuất #1. TODO: kiểm điều khoản Vertex AI (chưa tìm được văn bản chính chủ, có bài trên diễn đàn cộng đồng Google Cloud nói giới hạn tuổi áp dụng cả Vertex, chưa xác minh) |
| Hạn mức | Trang không ghi số. Xem trong AI Studio | Có backoff khi gặp lỗi 1011 | TODO: Tuan chụp hạn mức trong AI Studio |

### 2.3 Âm thanh, nguồn, màn hình trên ESP32-S3

**Nguồn và reset** (đề xuất #3):
- Theo [datasheet MAX98357A Rev 7](https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf): VDD 2,5–5,5 V. Công suất ra **3,2 W vào 4 Ω @ 5 V, THD+N 10 %** (2,5 W ở 1 %). PSRR 77 dB @ 217 Hz. UVLO 1,4–2,3 V. Mạch mẫu dùng **0,1 µF + 10 µF** ở VDD. GAIN: GND = 12 dB, để hở = 9 dB, VDD = 6 dB, VDD qua 100 kΩ = 3 dB. BCLK phải bằng 32, 48 hoặc 64 × LRCLK.
- Ước tính: 2 ampli ở 9 dB, âm lượng 80 (hệ số biên độ 0,64 theo `stlab_loopback_codec.cc`) vẫn có thể kéo đỉnh khoảng 1 A trên đường 5 V. TODO: đo thật, đây là ước tính chưa đo.
- Theo [ESP32-S3 schematic checklist](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html): nguồn 3,3 V nên ≥ 500 mA, ≥ 10 µF ở lối vào. Nguồn không ổn định thì dùng chip giám sát nguồn với ngưỡng khoảng 3,0 V.
- Theo [ESP-IDF reset reasons](https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/misc_system_api.html): có riêng `ESP_RST_BROWNOUT` và `ESP_RST_PWR_GLITCH`. Log hiện chỉ có `POWERON` và `SW`, nên chưa có bằng chứng là brownout.
- TODO: bo clone N16R8 có diode hoặc cầu chì trên đường 5 V không, LDO mã gì, dropout bao nhiêu (`wiring-s3.md` dòng 171 đang ghi TODO).

**AEC và mic** (đề xuất #4, #7):
- [ESP-SR AFE](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/README.html): vào 16 kHz 16 bit xen kênh (M = mic, R = ref). Trang **không** ghi dung sai trễ ref. AGC: tăng tín hiệu yếu, nén tín hiệu mạnh.
- [Espressif Microphone Design Guidelines](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/Espressif_Microphone_Design_Guidelines.html):
  - Mic SNR ≥ 62 dB (khuyên > 64), độ nhạy số ≥ −26 dB.
  - Lỗ thu > 1 mm, sâu/đường kính < 2:1, cộng hưởng > 9 kHz, ron silicone hoặc xốp ép chặt.
  - Thử kín: bịt lỗ bằng đất nặn, phát ồn trắng 90 dB ở 0,5 m, phải giảm ≥ 25 dB (khuyên 30 dB) trong dải 100 Hz–8 kHz.
  - Ở âm lượng tối đa: SPL tại mic ≤ 102 dB @ 1 kHz, đỉnh ref −3 đến −5 dB. THD ampli < 10 % @ 100 Hz, < 6 % @ 200 Hz, < 3 % trên 350 Hz.
  - Ref nên lấy sau DA, trước PA. Không nói phải loopback phần cứng hay phần mềm.
  - Vỏ v3 đã có ron xốp 1,2 mm. Còn thiếu phép thử kín bằng số.
- INMP441: SNR **61 dBA**, −26 dBFS, trạng thái NR/ND, tức không khuyến nghị cho thiết kế mới ([datasheet TDK qua DigiKey](https://www.digikey.cn/htmldatasheets/production/1431884/0/0/1/inmp441-datasheet.html)). Dùng tạm được, nhưng bản vỏ sau nên chọn mic có SNR ≥ 64 dB. TODO: chọn mã cụ thể, chưa tra.

**Màn hình / LVGL** (đề xuất #10): [LVGL tips cho Espressif](https://lvgl.io/docs/open/integration/chip_vendors/espressif/tips_and_tricks) khuyên `CONFIG_COMPILER_OPTIMIZATION_PERF` (nhanh hơn tới khoảng 30 %), `CONFIG_LV_ATTRIBUTE_FAST_MEM_USE_IRAM`, CPU 240 MHz (đã bật). Lịch sử crash màn chữ (2.5.2.5–2.5.2.8, f1d07f4) đã được khoanh vùng bằng tắt màn qua `server/screen.off`. Nên giữ log heap/PSRAM tối thiểu trong `boot.jsonl` (đã có trường `prev_min_heap`, nhưng log hiện ghi 0, TODO kiểm vì sao).

### 2.4 Sư phạm cho trẻ 2–5 tuổi

- **Tương tác người thật là then chốt.** [Kuhl, Tsao, Liu 2003, PNAS 100(15):9096](https://pubmed.ncbi.nlm.nih.gov/12861072/): trẻ 9 tháng phân biệt được âm tiếng Quan Thoại sau khoảng 5 h học với người thật, còn học qua video hoặc chỉ audio thì **không có tác dụng**. [Roseberry, Hirsh-Pasek, Golinkoff 2014, Child Development](https://doi.org/10.1111/cdev.12166) (TODO: chưa mở bản đầy đủ): trẻ 24–30 tháng học từ qua video call có tương tác qua lại. Gợi ý cho Cú Bông: **phản hồi phải đúng lúc, bám theo lời bé**, và phụ huynh cùng tham gia, không để máy thay người.
- **Tác tử hội thoại giúp được.** [Xu và cộng sự 2022, Child Development, doi:10.1111/cdev.13708](https://escholarship.org/content/qt1rw6t612/qt1rw6t612.pdf) (TODO: xác nhận PDF đúng bài): 117 trẻ 3–6 tuổi, tác tử hỏi kiểu dialogic reading cho hiệu quả hiểu truyện tương đương người lớn hỏi. [Xu và cộng sự 2021, Computers & Education, doi:10.1016/j.compedu.2020.104059](https://doi.org/10.1016/j.compedu.2020.104059): 90 trẻ 3–6 tuổi, hiểu truyện tương đương, nhưng trẻ nói với người lớn **phong phú hơn**. Gợi ý: cô hỏi mở, ngắn, chờ bé (BargeGate + VAD 600 ms đã đi đúng hướng). Phụ huynh vẫn cần để mở rộng vốn nói.
- **Robot không hơn tablet, cử chỉ không giúp.** [Vogt và cộng sự 2019, HRI, doi:10.1109/HRI.2019.8673077](https://research-portal.uu.nl/en/publications/second-language-tutoring-using-social-robots-a-large-scale-study/): 194 trẻ học từ tiếng Anh với robot (có tablet) tương đương học với tablet. Cử chỉ minh họa của robot không làm tăng kết quả. Vì vậy **đừng đầu tư động cơ hay cử chỉ**. Đầu tư vào nội dung, phản hồi và thời lượng.
- **Thời lượng màn hình.** [AAP "Media and Young Minds" 2016, Pediatrics 138(5):e20162591](https://publications.aap.org/pediatrics/article/138/5/e20162591/60503/Media-and-Young-Minds): trẻ 2–5 tuổi ≤ **1 h/ngày** nội dung chất lượng cao, người lớn cùng xem. [WHO 2019](https://www.who.int/publications/i/item/9789241550536): trẻ 2 tuổi xem màn hình kiểu ngồi yên ≤ 1 h, ít hơn thì tốt hơn (TODO: đối chiếu bảng 3–4 tuổi trong bản PDF). Cú Bông có màn nên nằm trong khuyến nghị này. Đề xuất #6.
- **Khung trình độ.** Cambridge Pre A1 Starters dành cho trẻ khoảng **7–12 tuổi** ([Cambridge, trang DE](https://cambridgeenglish.org/de/exams-and-tests/young-learners-english/starters/why-take-the-test)), lớn hơn nhóm 2–5. Chỉ nên dùng danh sách từ Pre A1 làm **tham khảo từ vựng** cho Seed, không dùng mục tiêu thi.
- **TPR và lặp lại:** giáo trình Seed đã có "đọc mẫu + bé nói theo". Chưa tìm được nguồn có bình duyệt riêng cho TPR ở trẻ 2–5 với máy. TODO, không khẳng định.

### 2.5 An toàn và dữ liệu trẻ em

- **Hiện trạng tốt:** có `consent.json` (phụ huynh đồng ý). Dump WAV chẩn đoán tự xóa sau 1 ngày (`bridge.py:172–182`). Thiết bị bị khóa bằng token + danh sách bo. Khóa API để trong biến môi trường.
- **Việt Nam:** [Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15](https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx) có hiệu lực **01/01/2026**, hướng dẫn bởi [Nghị định 356/2025/NĐ-CP](https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx). Theo [Báo Luật sư VN](https://lsvn.vn/quy-dinh-ve-bao-ve-du-lieu-ca-nhan-trong-mot-so-hoat-dong-tu-nam-2026-a161847.html), dữ liệu trẻ em nằm ở Điều 24: dưới 7 tuổi thì người đại diện đồng ý; từ đủ 7 tuổi cần cả trẻ và người đại diện đồng ý. Luật cũng có quy định về chuyển dữ liệu cá nhân ra nước ngoài (giọng bé gửi tới máy chủ Google). TODO: đối chiếu nguyên văn Điều 24 và điều về chuyển dữ liệu xuyên biên giới. TODO: kiểm Nghị định 13/2023 còn hiệu lực phần nào sau khi Luật 91 có hiệu lực. Không tự kết luận.
- **Mỹ (COPPA, tham khảo nếu sau này bán ra ngoài):** quy tắc sửa đổi đăng [Federal Register 2025-04-22](https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule), có hiệu lực 2025-06-23, hạn tuân thủ **2026-04-22**. Ghi âm giọng trẻ được tính là thông tin cá nhân. Ngoại lệ hẹp: được thu audio chỉ để đáp yêu cầu của trẻ, không kèm thông tin khác (TODO: đọc nguyên văn 16 CFR 312).
- **Đề xuất nhỏ (S):** mẫu đồng ý cho phụ huynh ghi rõ "giọng bé được gửi tới Google (Gemini)". Có trang hoặc lệnh xóa hồ sơ bé (`learners.json`, voiceprint) theo yêu cầu. Không đưa tên thật của bé vào prompt nếu không cần (dùng biệt danh, hiện đã có `ALLOWED_NICKNAMES`).

### 2.6 Sản phẩm tương tự và khoảng trống khác trong repo

- **Phụ thuộc đám mây.** Robot Moxie (Embodied) ngừng hoạt động khi công ty đóng cửa cuối 2024, vì "trí thông minh" nằm trên máy chủ (theo báo chí, vd. [Axios 2024-12-10](https://www.axios.com/2024/12/10/moxie-kids-robot-shuts-down); đây là nguồn báo chí, không phải thông báo chính chủ). Cú Bông cũng phụ thuộc Gemini và máy lab. Nên có **chế độ offline tối thiểu**: phát bài đọc mẫu có sẵn từ thẻ hoặc assets khi mất mạng. Màn logo "mất mạng" (2.5.2.16) mới chỉ báo trạng thái.
- **Kiểm thử:** có khoảng 40 `server/test_*.py` và gate firmware `check_*.py`, rất tốt. Còn thiếu: (a) thử phiên dài hơn 15 phút (sau khi làm #2); (b) thử ngắt mạng giữa buổi; (c) thử nguồn: phát nhạc to 10 phút, đếm reset trong `boot.jsonl`.
- **Giám sát:** có `boot.jsonl`, `mic.jsonl`, `metric_line`. Nên có tổng hợp hằng ngày: số phiên, phút, số lần reset, clip %, tỉ lệ `user=''`. Voice-tuner đang đọc tay.
- **Báo cáo phụ huynh:** chưa có (đề xuất #6).
- **Pin:** chưa thiết kế (README: chỉ dùng cell có mạch bảo vệ, có mạch sạc/tăng áp 5 V, ngăn pin bắt vít). Lưu ý: 2 ampli kéo đỉnh khoảng 1 A trở lên (ước tính) thì mạch tăng áp phải chịu dòng đỉnh, không chỉ dòng trung bình. TODO: tính khi chọn mạch.
- **Vỏ:** bản in v3 còn nhiều mối chưa thử (vít giấu mỏ/bụng, nấc khóa vòng ép, gờ rời). Đang chờ Tuan in, ngoài phạm vi báo cáo này.

---

## 3. Không nên làm hoặc chưa cần

| Việc | Lý do |
|---|---|
| Nâng cả firmware lên xiaozhi v2.6.0 ngay | Không có sửa lỗi AEC hay NoAudioCodec. Mục đáng lấy (reset reason) đã tự làm. Rủi ro hỏng 4 patch |
| Chuyển sang `gemini-3.8-live-extended-thinking` | Thêm trễ suy nghĩ, không hợp với trẻ cần phản hồi nhanh |
| Bật affective dialog | Không có ở 3.8 (chỉ có ở 2.5) |
| AEC phía máy chủ (xinnan v0.9.6) | Mình dùng cầu nối Gemini riêng, đã có AEC trên bo + BargeGate. Chỉ xét khi #3 và #4 đều thất bại |
| Thêm động cơ hoặc cử chỉ cho Cú | Vogt 2019: cử chỉ robot không tăng hiệu quả học từ |
| Dùng mục tiêu thi Cambridge Starters | Dành cho trẻ 7–12 tuổi |
| Wake word | Đã có nút nói. Wake word làm tăng kích hoạt nhầm khi phụ huynh nói chuyện (đang `CONFIG_WAKE_WORD_DISABLED=y`) |
| Huấn luyện model riêng | Trái quy tắc dự án (chỉ dùng model có sẵn) |
| MCP 2026-07-28 | Cầu nối tự viết. Giao thức cũ vẫn được upstream hỗ trợ song song |
| Đổi gói âm thanh 60 ms xuống 20 ms | 60 ms vẫn trong khoảng 20–100 ms Google nêu. Đổi thì tốn CPU và băng thông, chưa có số đo trễ cho thấy cần |

---

## 4. Danh sách nguồn (truy cập 2026-11-30)

**Firmware / máy chủ**
- 78/xiaozhi-esp32 releases: https://github.com/78/xiaozhi-esp32/releases
- Mã nguồn v2.5.2 (bản ghim `claude-workspace/community/78-xiaozhi-esp32`): `main/audio/codecs/no_audio_codec.cc`, `main/mcp_server.cc`, `main/application.cc`, `main/audio/engines/afe_audio_engine.cc`
- xinnan-tech/xiaozhi-esp32-server releases: https://github.com/xinnan-tech/xiaozhi-esp32-server/releases

**Gemini**
- Models: https://aistudio.google.com/docs/models
- Live capabilities: https://aistudio.google.com/docs/live-api/capabilities
- Session management: https://aistudio.google.com/docs/live-api/session-management
- Best practices: https://aistudio.google.com/docs/live-api/best-practices
- Pricing: https://aistudio.google.com/docs/pricing
- Rate limits: https://aistudio.google.com/docs/rate-limits
- Gemini API Additional Terms (hiệu lực 2026-03-23): https://aistudio.google.com/docs/terms

**Phần cứng**
- MAX98357A datasheet Rev 7 (19-6779): https://www.analog.com/media/en/technical-documentation/data-sheets/MAX98357A-MAX98357B.pdf (đọc bản sao PDF)
- INMP441 datasheet (TDK, bản DigiKey): https://www.digikey.cn/htmldatasheets/production/1431884/0/0/1/inmp441-datasheet.html
- ESP32-S3 schematic checklist: https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html
- ESP-IDF misc system API (reset reasons): https://docs.espressif.com/projects/esp-idf/en/latest/esp32s3/api-reference/system/misc_system_api.html
- ESP-SR AFE: https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/README.html
- Espressif Microphone Design Guidelines: https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/Espressif_Microphone_Design_Guidelines.html
- LVGL tips & tricks (Espressif): https://lvgl.io/docs/open/integration/chip_vendors/espressif/tips_and_tricks

**Sư phạm**
- Kuhl, Tsao, Liu 2003, PNAS: https://pubmed.ncbi.nlm.nih.gov/12861072/
- Roseberry, Hirsh-Pasek, Golinkoff 2014, Child Development: https://doi.org/10.1111/cdev.12166
- Xu và cộng sự 2022, Child Development: https://escholarship.org/content/qt1rw6t612/qt1rw6t612.pdf
- Xu và cộng sự 2021, Computers & Education: https://doi.org/10.1016/j.compedu.2020.104059
- Vogt và cộng sự 2019, HRI: https://research-portal.uu.nl/en/publications/second-language-tutoring-using-social-robots-a-large-scale-study/
- AAP 2016, Media and Young Minds: https://publications.aap.org/pediatrics/article/138/5/e20162591/60503/Media-and-Young-Minds
- WHO 2019, trẻ dưới 5 tuổi: https://www.who.int/publications/i/item/9789241550536
- Cambridge Pre A1 Starters: https://cambridgeenglish.org/de/exams-and-tests/young-learners-english/starters/why-take-the-test

**Pháp lý**
- Luật 91/2025/QH15: https://thuvienphapluat.vn/van-ban/Bo-may-hanh-chinh/Luat-Bao-ve-du-lieu-ca-nhan-2025-so-91-2025-QH15-625628.aspx
- Nghị định 356/2025/NĐ-CP: https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-356-2025-ND-CP-huong-dan-Luat-Bao-ve-du-lieu-ca-nhan-687428.aspx
- Báo Luật sư VN (bài tóm tắt Điều 24, nguồn thứ cấp): https://lsvn.vn/quy-dinh-ve-bao-ve-du-lieu-ca-nhan-trong-mot-so-hoat-dong-tu-nam-2026-a161847.html
- COPPA, Federal Register 2025-04-22: https://www.federalregister.gov/documents/2025/04/22/2025-05904/childrens-online-privacy-protection-rule

**Sản phẩm tương tự**
- Axios 2024-12-10 (Moxie, nguồn báo chí): https://www.axios.com/2024/12/10/moxie-kids-robot-shuts-down

**Trong repo**
- `server/live/bridge.py` (dòng 1–60, 172–182, 280–335, 1345, 1656)
- `firmware/xiaozhi-s3/boards/stlab-s3/config.h`, `stlab_loopback_codec.cc`
- `firmware/xiaozhi-s3/build-src/sdkconfig`
- `hardware/wiring-s3.md`
- `server/runtime/boot.jsonl` (chỉ đếm `reset_reason`, không trích MAC)
- `README.md` mục "Câu hỏi chờ"
