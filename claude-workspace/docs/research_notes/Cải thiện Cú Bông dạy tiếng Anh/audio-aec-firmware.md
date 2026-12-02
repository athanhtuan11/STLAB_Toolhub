# Audio front-end trên bo (AEC, VAD, ngắt lời, độ nhạy mic) – Cú Bông ESP32-S3

Ngày nghiên cứu: 2026-12-02. Phạm vi: firmware `maker/english-teacher/firmware/xiaozhi-s3` (fork xiaozhi-esp32 v2.5.2, chỉ đọc).
Không lặp lại báo cáo `reports/improvement-research-2026-11-30.md`. Các đề xuất ở đó: #3 nguồn/reset, #4 I2S duplex chung đồng hồ, #7 limiter mềm/AGC/thử kín mic, #10 tối ưu PERF. Ghi chú này bổ sung thêm.

**Hiện trạng đọc từ mã (đã kiểm ngày 2026-12-02):**
- `community/78-xiaozhi-esp32/main/idf_component.yml:43` ghim `espressif/esp-sr: ==2.4.7`.
- `afe_audio_engine.cc:141–179`:
  - AFE: `afe_config_init(fmt, models, AFE_TYPE_FD, AFE_MODE_LOW_COST)`, `aec_mode = AEC_MODE_FD_LOW_COST`, `aec_nlp_level = AEC_NLP_LEVEL_VERYAGGR`, `ns_init = false`, `agc_init = false`, `memory_alloc_mode = AFE_MEMORY_ALLOC_MORE_PSRAM`.
  - VAD: **`vad_mode = VAD_MODE_0`**, **`vad_min_noise_ms = 100`**. Bản gốc không đặt `vad_min_speech_ms`, `vad_delay_ms`, `aec_filter_length` hay `afe_linear_gain`, nên các thông số này lấy mặc định của `afe_config_init`.
- `boards/stlab-s3/config.h`: `STLAB_AEC_REF_DELAY_MS 45`, `STLAB_AEC_AUTO_DELAY 1`, `STLAB_MIC_SHIFT 12`, `STLAB_MAX_VOLUME 80`, telemetry 2000 ms.
- `stlab_loopback_codec.cc`:
  - Ring tham chiếu ~1 s (16384 mẫu) nằm trong PSRAM.
  - Mẫu được ghi vào ring **lúc Write**, không phải lúc mẫu thật sự ra loa.
  - Khi loa ngừng ghi (idle), phần ref còn lại được xả hết. Khi lượng tồn vượt `delay + 2*burst + n`, con trỏ đọc bị kéo về `wp - delay` (dòng 97–100).
  - Task `aec_lag` chạy mỗi ~1 s, tính tương quan chéo trong khoảng 0–400 ms rồi chỉnh delay lúc chạy.
- Mic được cắt cứng bằng `std::clamp` (dòng 156).

## 1. Cấu hình ESP-SR AFE nên dùng (1 mic + ampli I2S + tham chiếu phần mềm) và lỗi đã biết khi chạy lâu

### Takeaway
AFE đang dùng ở mức chặt nhất: NLP `VERYAGGR` và VAD mức kém nhạy nhất (`VAD_MODE_0`, khoảng im chỉ 100 ms). Cấu hình này dễ nuốt giọng bé khi cô đang nói hoặc ngay sau khi cô nói.

Chưa tìm thấy bản sửa nào trong changelog esp-sr cho lỗi "AEC trôi sau N phút". Nguyên nhân dễ xảy ra nhất theo nguồn sơ cấp là **tham chiếu lệch trễ, trễ nhảy theo bội số khung DMA**, cộng thêm **mic bị clip gây vọng phi tuyến**. Cả hai đều do phía mình gây ra, không phải lỗi thư viện.

### Cited Findings
- `afe_config_t` (esp-sr master, `include/esp32s3/esp_afe_config.h`) – [esp_afe_config.h](https://raw.githubusercontent.com/espressif/esp-sr/master/include/esp32s3/esp_afe_config.h):
  - `aec_nlp_level`: mặc định `AEC_NLP_LEVEL_AGGR`. Xiaozhi đang dùng `VERYAGGR`, mạnh hơn mặc định một bậc.
  - `vad_mode`: từ `VAD_MODE_0` đến `VAD_MODE_4`.
  - `vad_min_speech_ms`: phải > 32 ms, mặc định 128 ms.
  - `vad_min_noise_ms`: phải > 64 ms, mặc định 1000 ms.
  - `vad_delay_ms`: mặc định 128 ms.
  - `vad_mute_playback`: "If true, the playback will be muted for vad detection", mặc định false.
  - `agc_compression_gain_db`: mặc định 9. `agc_target_level_dbfs`: mặc định 3 (tức −3 dBFS).
  - `afe_linear_gain`: trong khoảng [0.1, 10.0].
  - `afe_ns_mode`: `AFE_NS_MODE_WEBRTC` hoặc `AFE_NS_MODE_NET` (dùng model nsnet).
  - `AFE_TYPE_FD`: "Full duplex scenarios, including nonlinear noise suppression". `AFE_TYPE_SR`: "excluding nonlinear noise suppression".
  - Header có trường `aec_filter_length` nhưng không ghi đơn vị hay giá trị mặc định (TODO).
- Tài liệu VADNet (esp-sr latest): "The larger the mode, the higher the speech trigger probability". Ví dụ trong tài liệu dùng `VAD_MODE_1`, `vad_min_noise_ms=1000`, `vad_min_speech_ms=128`, `vad_delay_ms=128`. VAD có thể trễ 1–3 khung, nên AFE V2.0 có `vad_cache` để giữ đầu câu. Runtime có `enable_vad`, `disable_vad` và `reset_vad` – [ESP-SR VADNet](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/vadnet/README.html)
- Changelog esp-sr (bản mới nhất 2.6.1; trang không ghi ngày) – [CHANGELOG](https://github.com/espressif/esp-sr/blob/master/CHANGELOG.md):
  - 2.4.3: thêm Full-Duplex AEC/AFE cho S3 và P4.
  - 2.4.5: sửa lỗi xung đột esp-dl và esp-sr trên S3.
  - **2.5.0: "Add minimum energy threshold to VADNet"**.
  - 2.5.4 (đã yanked): thêm nsnet3. 2.5.5: sửa lỗi bộ nhớ nsnet3 và cập nhật interface AFE.
  - 2.1.5: sửa lỗi ringbuf. 2.1.4: sửa rò bộ nhớ multinet.
  - **Không có mục nào về AEC trôi, trễ hay hội tụ khi chạy lâu.**
- Tài liệu AFE chỉ yêu cầu dữ liệu xen kênh M/R, 16 kHz, 16 bit; `fetch_with_delay()` có timeout mặc định 2000 ms. Trang **không** ghi dung sai trễ của tham chiếu – [ESP-SR AFE](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/audio_front_end/README.html)
- Ca tương tự nhất (ESP32-S3 N16R8, mic MEMS + ampli I2S, **không codec, ref phần mềm**, ESP-SR 2.6.0, issue mở 2026-11-18) – [esphome-audio-stack #19](https://github.com/n-IA-hane/esphome-audio-stack/issues/19):
  - Trễ vọng **thay đổi mỗi lần loa bắt đầu phát**, trong khoảng 97–161 ms, và nhảy theo **bậc 32 ms**, tức bằng một khung DMA.
  - Nguyên nhân: ref được lưu lúc xếp hàng chứ không phải lúc phát, trong khi lượng tồn ở DMA TX/RX thay đổi.
  - Trong cùng một phiên, trễ đổi 8/10 lần với `filter_length 4` và 2/10 lần với 8.
  - `filter_length 4` gần như không khử được vọng (0,2–1,1 dB). `filter_length 8` khử được 27–45 dB, nhưng CPU core0 lên ~32 % lúc nghỉ và ~50–70 % lúc phát. Giọng sau AEC thấp hơn 2–3 dB.
  - Đề xuất: căn ref lại **một lần mỗi lần bắt đầu phát** để ref đi trước vọng cố định khoảng 10–30 ms, hoặc bỏ phần RX tồn đọng lúc bắt đầu phát.
  - Hội tụ chỉ mất khoảng 1 s, nên hội tụ không phải nguyên nhân.
- xiaozhi #2383 (CoreS3, cập nhật 2026-11-27) – [xiaozhi-esp32 #2383](https://github.com/78/xiaozhi-esp32/issues/2383):
  - Triệu chứng: sau lượt đầu, trong khoảng 60 s server không còn thấy giọng người dù loa đã tắt.
  - Số đo của wilbeibi: khi loa không phát, giọng trước và sau AEC chỉ chênh ~0,1 dB. Nguyên nhân thật là **gain mic quá cao (37,5 dB) làm clip khi loa phát, sinh vọng phi tuyến mà AEC không khử được**. Hạ xuống 27 dB thì hết.
  - Cấu hình đã chạy: `FD_LOW_COST` + NLP `VERY_AGGRESSIVE`.
  - Watchdog: `audio_afe` chiếm hết CPU1 khi bật AEC cả lúc chờ wake word. Sửa bằng cách chỉ bật AEC trong phiên. Ghim `opus_codec` sang core 1 thì hết giật tiếng.
- Một dự án INMP441 + MAX98357A + XIAO ESP32-S3 dùng ESP-SR AFE ghi trong README rằng AEC "works with SR mode, not VC mode". README không có số đo – [aec-test](https://github.com/nischalj10/aec-test/blob/main/README.md)

### Inferences
- **Clip là nghi phạm số 1, giống #2383.** `config.h` đã ghi clip 2–5 %, có lúc 38 %. Mic `>>12` rồi `clamp` cứng, nên khi loa ở mức 80 tiếng vọng to sẽ bị cắt. Đó là vọng phi tuyến mà AEC tuyến tính không khử được, và NLP `VERYAGGR` sẽ bù bằng cách đè luôn cả giọng bé.
  - Thử thứ tự: hạ trần âm lượng (80 → 60) hoặc `MIC_SHIFT 13` **chỉ khi loa đang phát**, kết hợp limiter mềm (đề xuất #7 cũ).
- **Ref lệch theo bậc khung.** Firmware ghi ref lúc `Write` giống ca #19, và có nhánh xả ref khi idle, nên trễ thật có thể nhảy ±1–2 khung DMA mỗi lần cô bắt đầu nói.
  - Auto-lag chỉ đo mỗi ~1 s khi có tương quan, nên vài giây đầu mỗi lượt có thể lệch.
  - Bộ lọc FD_LOW_COST có thể ngắn (chưa rõ độ dài, TODO). Nếu bước nhảy vượt độ dài bộ lọc thì AEC gần như không khử.
- **Cấu hình VAD hiện tại kém nhạy với bé.** `VAD_MODE_0` là mức ít kích hoạt nhất (tài liệu: mode càng lớn càng dễ kích hoạt). `vad_min_noise_ms=100` cắt câu rất sớm khi bé ngập ngừng.
  - Nên thử `VAD_MODE_1`/`2` và `vad_min_noise_ms` 300–500. Server đã có VAD riêng (600 ms), nên VAD trên bo chủ yếu để báo trạng thái hoặc gate.
- **Có thể thử NLP `AEC_NLP_LEVEL_AGGR`** (mặc định của Espressif) thay cho `VERYAGGR` để bớt đè giọng khi bé nói cùng lúc với cô. Đánh đổi: còn sót vọng nhiều hơn, BargeGate phải chặt hơn. Cần chạy A/B bằng telemetry.
- **`vad_mute_playback`**: nếu bật thì VAD sẽ bỏ qua lúc loa phát, tức là mất khả năng ngắt lời bằng VAD trên bo. Giữ `false`.
- **Không nên nâng esp-sr chỉ để sửa lỗi 35 phút**, vì changelog không có bản sửa liên quan. Mục đáng cân nhắc là 2.5.0 (ngưỡng năng lượng tối thiểu cho VADNet), giúp chống vọng nhỏ kích hoạt VAD. Rủi ro: lệch API với xiaozhi v2.5.2, mà 2.5.5 còn "Update AFE interface". Chỉ thử trên nhánh riêng.

### Gaps
- Độ dài bộ lọc mặc định của `AEC_MODE_FD_LOW_COST` và đơn vị của `aec_filter_length` (số khung 16 ms?) không có trong header lẫn tài liệu đã đọc → TODO: đọc `afe_config_init` hoặc in `afe_config->aec_filter_length` ra log lúc khởi động.
- Trang tài liệu AEC riêng của esp-sr (`audio_front_end/aec.html`) trả 404. Chưa tìm được dung sai trễ chính thức.
- Không tìm thấy issue esp-sr nào mô tả AEC suy giảm theo thời gian, hay phân mảnh PSRAM làm hỏng AFE.

## 2. xiaozhi-esp32 upstream (78/xiaozhi-esp32): AEC trên bo và trên server, realtime, ngắt lời

### Takeaway
Upstream chỉ bật AEC trên bo (`CONFIG_USE_DEVICE_AEC`) cho các bo **có codec trả tham chiếu phần cứng** (`AUDIO_INPUT_REFERENCE`, ví dụ ES7210/ES8311). Bo không codec như INMP441 + MAX98357A **không được hỗ trợ chính thức**. Cách ref phần mềm của STLab là tự làm.

Đến 2026-11-29, các sửa đổi mới nhất là về khung bit I2S duplex (PR #2462) và gain kênh ref (PR #2437). Chưa có gì cho bo không codec.

### Cited Findings
- PR #2329 (merge 2026-10-20) – [xiaozhi-esp32 PR #2329](https://github.com/78/xiaozhi-esp32/pull/2329):
  - Cơ chế: AEC bật thì bo gửi listen mode `realtime`; AEC tắt thì gửi `auto` và tạm dừng xử lý âm thanh khi bo nói, nên không ngắt lời bằng giọng được.
  - `USE_DEVICE_AEC` chỉ có cho các bo nằm trong whitelist `depends on` ở `main/Kconfig.projbuild`. Bo ngoài danh sách bị Kconfig **lặng lẽ bỏ qua**.
  - Thử ngắt lời bằng loa ở 0,5 m: dừng phát sau 0,88–1,19 s, cả 3/3 lần. Nhưng **mất đầu câu ngắt lời ở mọi lần**, nhận dạng kém dù khi bo im thì nhận đúng.
  - Tác giả nghi double-talk bị NLP `VERY_AGGRESSIVE` đè, nhưng chưa xác nhận.
  - Maintainer yêu cầu so sánh AEC bật/tắt khi không phát, và lưu audio trước ASR để nghe lại.
- #2383 (mở, 2026-11-27): v2.4.0 chuyển `AUDIO_INPUT_REFERENCE` của CoreS3 thành `false` vì bo "không wake được, như mic không thu". Có gợi ý tạm dùng `USE_SERVER_AEC` (ghi là không ổn định) hoặc nút bấm/wake để ngắt lời – [#2383](https://github.com/78/xiaozhi-esp32/issues/2383)
- PR #2462 (2026-11-29): khớp độ rộng khung I2S duplex của CoreS3, RX 4 slot 16 bit và TX 32 bit (PCM16 ở 16 bit cao), để mỗi khung đều 64 BCLK khi bật ref cho AEC trên bo. PR #2437 (2026-11-19): đặt gain kênh ref (MIC3) về 0 dB trên codec Waveshare – [GitHub search API, 78/xiaozhi-esp32 "AEC"](https://api.github.com/search/issues?q=repo:78/xiaozhi-esp32+AEC+in:title,body&sort=updated&per_page=30)
- #2121 (mở, 2026-11-09): đề xuất AEC/NS tự viết, tác giả tự nhận "tốn nửa tài nguyên, khử vọng tốt hơn, ngắt lời mượt hơn" so với ESP-SR AFE. Chưa merge và chưa kiểm chứng – cùng nguồn trên.
- Một fork khác cho ESP32-S3 với 2×INMP441 + MAX98357A dùng AEC trên bo với ref lấy "từ chính mẫu đã gửi ra", kèm AFE (AEC, BSS, VAD, WakeNet). Release không ghi đã kiểm ngắt lời – [serper/xiaozhi-esp32 release esp32s3-voice-v1.0.0](https://github.com/serper/xiaozhi-esp32/releases/tag/esp32s3-voice-v1.0.0)

### Inferences
- Bài học từ PR #2462 khớp với đề xuất #4 cũ (duplex chung BCLK/WS): **mỗi khung RX và TX phải có cùng số BCLK**. Khi làm duplex cho INMP441 + MAX98357A, cả hai cần chạy 64 BCLK/WS (32 bit/slot). INMP441 xuất dữ liệu 24 bit trong khung 32 bit; số liệu này cần đối chiếu datasheet (TODO, xem mục Gaps).
- Có thể nhận xét chéo với PR #2329: "mất đầu câu ngắt lời" cũng là triệu chứng của Cú Bông. Ngoài NLP, cần kiểm `vad_cache`: firmware có lấy `vad_cache` gửi kèm khi VAD vừa bật không (AFE V2.0 khuyến nghị làm vậy). TODO: grep `vad_cache` trong bản fork.
- Có thể sửa watchdog/CPU theo #2383: chỉ bật AEC khi đang trong phiên (xiaozhi đã có `enable_aec`/`disable_aec` theo bits) và ghim `opus_codec` sang core 1. Telemetry `heap`/`psram` không cho thấy CPU, nên cần thêm chỉ số CPU hoặc độ đầy ringbuffer của AFE (xem mục 4).
- Không có lý do kéo code upstream mới, vì không có mục nào cho NoAudioCodec. Kết luận này giống báo cáo 11-30.

### Gaps
- Không đọc được toàn bộ 55 kết quả tìm "AEC" trên upstream (API trả bị cắt ở 100k ký tự). Chưa thấy issue nào về INMP441 + MAX98357A + realtime.
- Chưa rõ upstream có tài liệu chính thức về `USE_SERVER_AEC` hay không. Chỉ thấy nhắc trong #2383 với ghi chú "không ổn định".

## 3. Thực hành ngắt lời / lượt nói với giọng trẻ (cao, nhỏ, chưa rõ)

### Takeaway
Không tìm được nguồn sơ cấp nào đo VAD bỏ sót giọng trẻ 2–5 tuổi. Các bằng chứng gián tiếp cho thấy VAD huấn luyện chung xử lý giọng trẻ kém, và double-talk thường làm mất đầu câu.

Hướng thực dụng là làm cho bé **dễ được nghe**: VAD nhạy hơn trên bo, `vad_cache` giữ đầu câu, NLP bớt gắt, cộng một kênh ngắt lời **không phụ thuộc âm thanh** như chạm màn hoặc nút (bo đã có XPT2046 và nút).

### Cited Findings
- Milling và cộng sự 2022 (trẻ tự kỷ): VAD tinh chỉnh riêng cho trẻ đạt ROC-AUC 0,662, VAD tổng quát trên cùng dữ liệu đạt 0,850. Nghĩa là giọng trẻ khó với VAD – [Frontiers in Computer Science 2022, 10.3389/fcomp.2022.837269](https://www.frontiersin.org/articles/10.3389/fcomp.2022.837269/text)
- Ngắt lời trên xiaozhi khi bo đang phát: dừng loa được nhưng mất đầu câu ở mọi lần thử – [PR #2329](https://github.com/78/xiaozhi-esp32/pull/2329)
- Upstream đề xuất dùng nút hoặc wake word để ngắt lời khi AEC không tin cậy – [#2383](https://github.com/78/xiaozhi-esp32/issues/2383)
- VAD trên ESP-SR có `vad_cache` để không mất đầu câu. `vad_min_speech_ms` mặc định 128 ms làm trễ thời điểm kích hoạt – [ESP-SR VADNet](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/vadnet/README.html)

### Inferences
Các đề xuất dưới đây suy từ nguồn ở trên, chưa có số đo cho trẻ:
- **Chạm-để-ngắt (push-to-interrupt)**: chạm vào màn mắt khi cô đang nói thì dừng loa, gửi barge ngay, rồi chuyển sang nghe. Cách này không phụ thuộc AEC, hợp với trẻ 2–5 tuổi và phụ huynh ngồi cạnh. Đổi lại phải dạy bé thao tác chạm.
- **Lượt nói có cấu trúc**: cô hỏi ngắn rồi dừng hẳn. Trong cửa sổ chờ câu trả lời, loa im hoàn toàn nên AEC không phải làm việc. Bo có thể nới VAD trong cửa sổ này (mode cao hơn, `min_noise` dài hơn) vì không có vọng.
- **VAD 2 chế độ**: khi loa phát thì chặt (tránh tự ngắt); khi loa im thì nhạy (`VAD_MODE_2`, `vad_min_speech_ms` ~64–96 ms vì bé nói từ đơn ngắn như "dog", "yes"). Phải đo tỉ lệ `user=''` và tỉ lệ tự ngắt trước và sau.
- Giọng bé có F0 cao (thường > 250 Hz, TODO nguồn), nằm trong dải mà AEC/NLP xử lý mạnh nếu loa nhỏ méo hài bậc cao. Thêm lý do để giảm méo loa và clip mic.

### Gaps
- Không có dữ liệu VAD hay ASR cho tiếng Anh do trẻ Việt 2–5 tuổi nói. Không có benchmark WebRTC/Silero/VADNet trên giọng trẻ.
- Chưa có nguồn về ngưỡng `vad_mode` của VADNet tương ứng xác suất bao nhiêu.

## 4. Kế hoạch chẩn đoán lỗi suy giảm sau ~35 phút bằng telemetry (2.5.2.17)

### Takeaway
Các trường `mic`, `ref`, `out`, `clip`, `vad`, `delay`, `lag`/`corr`, `heap`/`psram` đủ để tách 4 giả thuyết. Kết luận rút ra từ cách các trường này cùng thay đổi khi lỗi bắt đầu.

Nên thêm 3 trường rẻ: số lần tràn/thiếu ringbuffer feed/fetch của AFE, số lần delay đổi, và bộ đếm lệch mẫu giữa ghi loa và đọc mic (trôi đồng hồ).

### Cited Findings
- Trễ ref nhảy theo bậc khung DMA mỗi lần loa bắt đầu phát, và còn đổi giữa phiên – [esphome-audio-stack #19](https://github.com/n-IA-hane/esphome-audio-stack/issues/19)
- Clip mic khi loa phát gây vọng phi tuyến và làm "mất giọng" sau lượt đầu. Hạ gain thì khỏi – [#2383](https://github.com/78/xiaozhi-esp32/issues/2383)
- Ringbuffer feed đầy (173 lần trong 25 s) và watchdog `audio_afe` khi CPU1 quá tải – [#2383](https://github.com/78/xiaozhi-esp32/issues/2383)
- `reset_vad()` có sẵn để reset VAD lúc chạy – [ESP-SR VADNet](https://docs.espressif.com/projects/esp-sr/en/latest/esp32s3/vadnet/README.html)

### Inferences – bảng phân biệt (đọc `notifications/stlab_aec` của các buổi > 40 phút)

| Giả thuyết | Dấu hiệu trong telemetry khi lỗi bắt đầu (~35 ph) | Thử nghiệm xác nhận |
|---|---|---|
| A. Ref lệch hoặc trôi (2 I2S khác đồng hồ, ref xả lúc idle) | `delay` hoặc `lag` đổi bậc (bội số ~16/32 ms) hoặc dần chạm biên 0/300 ms; `corr` giảm; `out/mic` lúc loa phát **tăng** (khử kém); có thể tự ngắt nhiều hơn | Log số mẫu loa đã ghi và số mẫu mic đã đọc từ đầu phiên. Chênh lệch tăng tuyến tính nghĩa là trôi đồng hồ (ppm = độ dốc). Sửa: duplex chung BCLK (đề xuất #4) hoặc căn lại ref mỗi lần loa bắt đầu phát (#19) |
| B. NLP/AEC đè giọng bé (bộ lọc phân kỳ) | `mic` lúc bé nói vẫn ~−8…−12 dBFS nhưng `out` **thấp hẳn** dù `ref≈0` (loa im); `vad` → 0,01 | Khi loa im lâu > 2 s, so `out/mic`. #2383 cho thấy bình thường chỉ chênh ~0,1 dB. Nếu chênh > 6 dB lúc loa im thì AEC hoặc NLP đang hỏng. Thử nghiệm: khi `ref` im > 3 s, gọi `disable_aec` rồi `enable_aec` (hoặc tạo lại AFE ở ranh giới lượt). Nếu giọng về ngay thì đúng giả thuyết này |
| C. Clip, vọng phi tuyến | `clip` tăng dần theo thời gian (bé lại gần, cô to dần, âm lượng tăng); `out` lúc loa phát tăng | Đếm `clip` riêng lúc `ref>0` và lúc `ref≈0`. Thử trần âm lượng 60 hoặc tăng shift khi phát |
| D. Tài nguyên (heap/PSRAM, CPU, ringbuffer) | `heap`/`psram` giảm đơn điệu; số lần feed ringbuffer đầy tăng; khung VAD ít đi | Thêm trường `rb_full` (đếm lỗi feed) và `afe_ms` (thời gian xử lý một khung). Nếu PSRAM giảm dần thì tìm rò rỉ (màn chữ, karaoke) |
| E. Không phải bo (server/Gemini) | `mic`, `out`, `vad` trên bo bình thường nhưng server báo `user=''` | Nghe audio thô trên server cùng thời điểm (theo yêu cầu của maintainer ở PR #2329: lưu audio trước ASR) |

Các bước đề xuất:
1. Chạy một buổi > 40 phút. Xuất telemetry ra CSV, vẽ `out/mic` lúc loa im, `out/mic` lúc loa phát, `delay`, `lag`, `corr`, `clip`, `vad` và `psram` theo phút. Đánh dấu thời điểm voice-tuner thấy VAD tụt.
2. Nếu thấy B (`out` thấp khi loa im): thêm "AEC reset ở ranh giới lượt" (`disable_aec`/`enable_aec` hoặc `reset_vad`) khi loa im ≥ 3 s. Bản sửa rẻ, phạm vi hẹp.
3. Nếu thấy A: ưu tiên duplex chung đồng hồ. Trong lúc chờ đi lại dây, căn ref một lần mỗi khi loa bắt đầu phát bằng giá trị auto-lag gần nhất, không dựa vào việc xả ref.
4. Nếu thấy C: giảm âm lượng hoặc tăng shift khi phát, thêm limiter mềm, đo lại.
5. A/B cấu hình AFE, mỗi lần một biến: (i) NLP `AGGR` thay `VERYAGGR`; (ii) `vad_mode 1–2`, `vad_min_noise_ms 300–500`; (iii) in `aec_filter_length` mặc định ra log, thử tăng nếu được. Theo #19, CPU tăng khoảng 10 điểm % khi tăng filter, nên phải đo CPU cùng lúc.

### Gaps
- Chưa có telemetry thực tế của buổi > 40 phút để kiểm các giả thuyết. memory ghi "chờ buổi > 40 ph so [AEC-OTA]".
- Chưa đo trôi đồng hồ (ppm) giữa 2 kênh I2S simplex của ESP32-S3. Không tìm được số liệu công bố cho trường hợp này.
- Datasheet INMP441 (link TDK cũ trả về trang điều hướng) chưa đọc lại được trong phiên này. Các thông số SNR 61 dBA và khung 24 bit/64 SCK lấy từ báo cáo 11-30, vẫn để TODO xác nhận.
