# Backend AI của Cú Bông: cầu nối Gemini Live + máy chủ xiaozhi (nghiên cứu 2026-12-02)

Phạm vi: chỉ phía máy chủ (`server/live/bridge.py` và các file liên quan). Tài liệu Google đã chuyển từ `ai.google.dev/gemini-api/docs/...` sang `aistudio.google.com/docs/...` (redirect 301, kiểm 2026-12-02). Tất cả nguồn truy cập ngày 2026-12-02. Đây là ghi chú, chưa sửa code.

**Hiện trạng cầu nối (đọc repo 2026-12-02), để đối chiếu:**
- Model `gemini-3.8-live` (`bridge.py:34`).
- `context_window_compression=SlidingWindow()` để mặc định, không đặt `trigger_tokens`/`target_tokens` (`bridge.py:329`).
- Đã có `session_resumption` + xử lý `go_away` → `reconnect_live` (`bridge.py:330, 511–524, 1667–1690`). Báo cáo 2026-11-30 ghi là chưa có, nay đã làm.
- VAD tự động: start `LOW` (env `STLAB_LIVE_START_SENS`), end `HIGH`, `prefix_padding_ms=300`, `silence_duration_ms=600` (`bridge.py:161–163, 331–337`).
- `speech_config.language_code="vi-VN"` (`bridge.py:36, 342`). Ghi chú trong code: A/B ngày 2026-11-30 cho lượt tiếng Việt khoảng 2,4 s khi có, khoảng 2,9 s khi bỏ.
- Input transcription: `AudioTranscriptionConfig(language_codes=["vi-VN","en-US"], custom_vocabulary=asr_vocab())`, mặc định tối đa 100 từ (`bridge.py:290–316`).
- Tool response: `types.FunctionResponse(id, name, response)`, **không đặt `scheduling`** (`bridge.py:780`).
- Có Silero VAD cục bộ (`live/vad_gate.py`) và voiceid.
- Log `server/runtime/live.log` (UTF-16, khoảng 2,6 MB). Tự đo ngày 2026-12-02:
  - 288 lượt có `first_audio`: trung vị 934 ms, p90 1481 ms, max 33 887 ms. Chưa rõ mốc bắt đầu đo (TODO đọc code).
  - 40 lượt `user=''`: Gemini trả lời mà transcription không có chữ của bé.
  - 9 lần `APIError: 1008 … Session closed due to client inactivity`.
  - Không có dòng `[LIVE-RESUME] goaway` nào, nghĩa là resumption chưa từng chạy thật trong log hiện có.

---

## 1. Gemini Live API hiện nay (12/2026): model, giới hạn phiên, nén, resumption, VAD, barge-in, proactive, transcription, giá

### Takeaway
`gemini-3.8-live` (GA ngày 2026-09-15) là model đúng để dùng. Ba điểm trong tài liệu hiện hành đụng thẳng tới cầu nối:
- (a) native audio **không hỗ trợ `language_code` tường minh**, mâu thuẫn với số A/B tự đo của mình;
- (b) gọi hàm mặc định là **NON_BLOCKING** (bất đồng bộ), có tùy chọn `scheduling` mà mình chưa dùng;
- (c) sliding window nên đặt `trigger_tokens`/`target_tokens` thấp để giảm chi phí, vì audio tích lũy khoảng 25 token/s.

### Cited Findings
**Model và thay đổi gần đây**
- 2026-09-15: Gemini 3.8 Live và 3.8 Live Extended Thinking lên GA, "Engineered for sub-second conversational latency with native audio understanding" — [Changelog](https://aistudio.google.com/docs/changelog)
- Blog Google 2026-09-15: 3.8 Live có gọi hàm bất đồng bộ (vẫn nói trong khi tool chạy), "alphanumeric precision", hơn 97 ngôn ngữ, "incremental content updates". Bản Extended Thinking xếp #1 Artificial Analysis Speech-to-Speech. **Blog không đưa số đo độ trễ** — [Google Blog](https://blog.google/innovation-and-ai/technology/developers-tools/build-real-time-voice-applications-gemini-audio/)
- `gemini-3.1-flash-live-preview` ra ngày 2026-03-26, không có mục mới nào sau 06/2026 — [Changelog](https://aistudio.google.com/docs/changelog)
- 2026-09-18: Google giới hạn quyền dùng các model 2.5 cho người "đã dùng trước đây", nhưng "not deprecated" — [Changelog](https://aistudio.google.com/docs/changelog)
- Vertex ghi 2.5 Flash native audio GA ngày 2025-12-12, ngày ngừng 2026-12-13 (theo snippet tìm kiếm, chưa mở trang đầy đủ) — [Vertex AI docs](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/2-5-flash-live-api)
- 2026-08-26: Gemini 3.5 Transcribe và 3.5 Transcribe Live (STT streaming qua Live API, có kết quả tạm và kết quả chốt, nhiều chiến lược VAD) lên GA. 2026-11-17: thêm voice editing — [Changelog](https://aistudio.google.com/docs/changelog)

**Giới hạn phiên và ngữ cảnh**
- Audio-only không nén: **15 phút**. Audio + video: 2 phút. Mỗi kết nối khoảng **10 phút**. Bật nén thì phiên "không giới hạn thời gian" — [Session management](https://aistudio.google.com/docs/live-api/session-management)
- Handle resumption còn hiệu lực **2 h** sau lần phiên kết thúc gần nhất. Server gửi `GoAway` kèm `timeLeft`, sau đó đóng kết nối với ABORTED. Có tín hiệu `generationComplete` — [Session management](https://aistudio.google.com/docs/live-api/session-management)
- Trang session management **không ghi giá trị mặc định** của trigger/target cho sliding window, cũng không nói system instruction có được giữ lại hay không — [Session management](https://aistudio.google.com/docs/live-api/session-management)
- Audio tích lũy khoảng **25 token/s**. Ví dụ tiết kiệm chi phí: trigger **25 000** token, cửa sổ **8 000** token. Bản ghi cũ bị đẩy ra khi chạm trigger — [Best practices](https://aistudio.google.com/docs/live-api/best-practices)
- Context window: **128k** token cho model native audio, 32k cho các model Live khác — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)

**VAD và lượt nói**
- Các trường `automaticActivityDetection`: `disabled` (mặc định false), `start_of_speech_sensitivity`, `end_of_speech_sensitivity`, `prefix_padding_ms`, `silence_duration_ms`.
  - Khuyên `silence_duration_ms` 500–800 ms, mặc định server "approximately 800ms".
  - Ví dụ trong trang dùng `prefix_padding_ms=20`, cảnh báo đặt 0 có thể cắt đầu từ.
  - Trang không ghi mặc định của độ nhạy.
  — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- VAD thủ công: `disabled: true`, client gửi `activityStart`/`activityEnd`, không gửi `audioStreamEnd`. Ngưỡng im lặng cuối câu vẫn nên ≥ 500 ms — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Turn coverage mặc định của 3.8 Live: `TURN_INCLUDES_AUDIO_ACTIVITY_AND_ALL_VIDEO`. Của 2.5: `TURN_INCLUDES_ONLY_ACTIVITY` — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Barge-in: phát hiện tiếng người dùng thì server hủy phần đang sinh và gửi `interrupted`. **Các function call đang chờ bị bỏ**, server báo ID những call bị hủy — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)

**Gọi hàm, proactive, affective, thinking**
- Gọi hàm bất đồng bộ trên 3.8 Live: **mặc định `NON_BLOCKING`**, vẫn có `BLOCKING` để tương thích. `scheduling` có 3 giá trị: `SILENT`, `WHEN_IDLE`, `INTERRUPTED`. Bản 3.1 Flash Live chỉ chạy đồng bộ — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Proactive audio: **luôn bật** trên 3.8, đặt `false` thì báo lỗi. Bản 2.5 cấu hình được. Bản 3.1 không có — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Proactive audio tính tiền input cho **toàn bộ thời gian nghe**, output chỉ khi model nói — [Best practices](https://aistudio.google.com/docs/live-api/best-practices)
- Affective dialog: chỉ có ở 2.5 Flash Live Preview, **đã bỏ ở 3.8** — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Thinking: 3.8 Live **không hỗ trợ `thinkingLevel`, phải bỏ trường này**. Extended Thinking có low/medium/high — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)

**Ngôn ngữ, transcription, định dạng âm thanh**
- "Native audio models choose the language automatically and do not support an explicit `language_code`." Có 99 ngôn ngữ (mã BCP-47) — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Transcription: `input_audio_transcription` / `output_audio_transcription`. `custom_vocabulary` tối đa 1 000 mục, tốt nhất khoảng 100. Trang **không ghi tùy chọn `language_codes`** cho transcription của Live (tham số này chỉ có trong tài liệu Transcribe Live) — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities); [Live transcribe](https://aistudio.google.com/docs/live-api/live-transcribe.md.txt)
- Transcription trong phiên Live bị tính thêm tiền token text, cộng vào tiền audio — [Best practices](https://aistudio.google.com/docs/live-api/best-practices)
- Âm thanh: vào PCM 16 bit 16 kHz, ra 24 kHz. Gửi gói 20–40 ms (buffer phía client 20–100 ms), không gom khoảng 1 s rồi mới gửi — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities); [Best practices](https://aistudio.google.com/docs/live-api/best-practices)

**Giá (gói trả phí)**
- 3.8 Live, 3.8 Extended Thinking và 3.1 Flash Live dùng chung bảng giá:
  - audio vào 3,00 USD/1M token, khoảng 0,005 USD/phút;
  - audio ra 12,00 USD/1M token, khoảng 0,018 USD/phút;
  - text vào 0,75 USD/1M, text ra 4,50 USD/1M.
  - Gói free: "Free of charge".
  - Trang giá **không nói** ngữ cảnh tích lũy có bị tính lại ở mỗi lượt hay không.
  — [Pricing](https://aistudio.google.com/docs/pricing)
- 3.5 Transcribe: khoảng 0,005 USD/phút. 3.5 Transcribe Live: khoảng 0,009 USD/phút — [Pricing](https://aistudio.google.com/docs/pricing)
- Hạn mức (rate limit): changelog 06–12/2026 không có mục nào về hạn mức Live — [Changelog](https://aistudio.google.com/docs/changelog)

### Inferences
- **`language_code="vi-VN"`**: tài liệu nói không hỗ trợ, nhưng A/B nội bộ thấy nhanh hơn khoảng 0,5 s.
  - Có thể server bỏ qua trường này và khác biệt đo được chỉ là nhiễu (mẫu A/B nhỏ?), hoặc có hành vi chưa được ghi trong tài liệu.
  - Nên đo lại với ≥ 20 lượt mỗi nhánh, cùng câu, cùng giờ, rồi so trung vị và p90. Chưa nên bỏ trường này dựa trên tài liệu mà chưa đo lại.
- **`AudioTranscriptionConfig(language_codes=[...])`**: tham số không có trong tài liệu Live. Log không có dòng "ASR hints khong dung", tức SDK không báo lỗi. Nhưng chưa có bằng chứng server dùng nó.
  - `custom_vocabulary` (≤ 100) thì có trong tài liệu, giữ nguyên.
- **Gọi hàm NON_BLOCKING mặc định**: cô có thể nói tiếp trong lúc tool (đổi bài, đổi màn, âm lượng) chưa xong, và khi bé ngắt lời thì call đang chờ bị hủy.
  - Việc nên làm: tool cập nhật trạng thái im lặng (màn, âm lượng) thì đặt `scheduling=SILENT`. Tool cần cô nói theo kết quả (bài mới) thì `WHEN_IDLE`.
  - TODO kiểm SDK google-genai đặt `scheduling` ở `FunctionResponse` như thế nào. Kiểm thêm có tool nào bị "mất" khi bé ngắt lời không (log `[LIVE-TOOL]` 153 dòng).
- **Phiên dài > 35–40 phút**:
  - Theo tài liệu, sliding window đã bỏ được trần 15 phút. Cứ khoảng 10 phút server lại GoAway một lần, nên phiên 40 phút có khoảng 3–4 lần nối lại.
  - Log hiện có **0 lần GoAway**, tức đường nối lại chưa từng được thử thật. Lỗi ở khoảng 35–40 phút có thể nằm ở chỗ nối lại thất bại (`goaway_fail`), hoặc `1008 client inactivity` khi bo im lâu.
  - Cần một phép thử 45 phút có ghi log `[LIVE-RESUME]`.
- **Chi phí**: audio khoảng 25 token/s, nên 40 phút ≈ 60 000 token, vẫn dưới 128k. Nếu không đặt trigger thì ngữ cảnh có thể phình gần tới giới hạn trước khi bị cắt.
  - Đặt trigger khoảng 25k, target khoảng 8k theo ví dụ của Google thì khoảng 16 phút gần nhất được giữ lại. Đủ cho một buổi học, và ngữ cảnh ngắn thì mỗi lượt nhẹ hơn.
  - Mất chi tiết đầu buổi là cái giá phải trả. Cầu nối đã có cơ chế gửi `[lesson]`, nên nhắc lại mục tiêu bài sau mỗi lần nối lại.
- **Proactive audio luôn bật** + tính tiền input suốt thời gian nghe: để bo mở luồng mic khi không ai nói vẫn tốn tiền. Cổng VAD cục bộ (Silero) chỉ gửi khi có tiếng là đúng hướng. TODO kiểm cầu nối có gửi khung im lặng liên tục không.

### Gaps
- Giá trị mặc định trigger/target của `SlidingWindow()`: không có trong tài liệu.
- Hạn mức Live (số phiên đồng thời, RPM, token/phút) của project: trang rate limits không ghi số. Cần xem trong AI Studio (TODO Tuan chụp màn hình).
- Định dạng và độ dài của `timeLeft` trong GoAway: không ghi.
- Có tính lại ngữ cảnh ở mỗi lượt (Live) không: trang giá không nói. OpenAI thì có tính lại (xem mục 4).
- Server có dùng `language_code` / `language_codes` thật không: chỉ đo mới biết.

---

## 2. Giảm trễ đầu-cuối và xử lý giọng trẻ (câu ngắn, phát âm sai)

### Takeaway
- **Kỹ thuật đo được tác dụng nhất là "VAD lai"**: server giữ việc phát hiện bắt đầu nói; Silero cục bộ phát hiện bé ngừng nói thì gửi `audio_stream_end` để chốt lượt sớm, thay vì chờ 600 ms im lặng ở server. Google mô tả cách này cho Transcribe Live. Với 3.8 Live thì phải thử.
- Với trẻ 2–5 tuổi: `prefix_padding_ms` 300 là hợp lý (tránh cắt đầu từ ngắn). Ưu tiên `custom_vocabulary` theo buổi.
- Có thể chạy song song 3.5 Transcribe Live (rẻ, khoảng 0,009 USD/phút) để chấm từ bé nói, thay cho transcription trong Live (đang có 40 lượt rỗng).

### Cited Findings
- VAD lai (Transcribe Live): VAD server bắt đầu lượt; VAD phía client gửi `audio_stream_end` khi người nói dừng → chốt lượt nhanh hơn ("zero-latency turn finalization"). Nếu client không bắn thì server tự chốt — [Live transcribe](https://aistudio.google.com/docs/live-api/live-transcribe.md.txt)
- Transcribe Live (`gemini-3.5-transcribe-live`):
  - có `interim_input_transcription` (tạm) và `input_transcription` (chốt);
  - `language_codes` để trống thì tự nhận diện, kể cả trộn ngôn ngữ; truyền mã BCP-47 thì thiên về ngôn ngữ đó;
  - `custom_vocabulary` ≤ 1 000 (tốt nhất ~100);
  - chế độ `VERBATIM` (mặc định) hoặc `SMART`;
  - phiên streaming tối đa 10 phút, không có timestamp theo từ.
  — [Live transcribe](https://aistudio.google.com/docs/live-api/live-transcribe.md.txt)
- 3.5 Transcribe tự chuyển mã trong câu và giữa câu, custom vocabulary tới 1 000 từ. WER **4,0 % streaming / 2,6 % non-streaming** (số của Google, không ghi tập dữ liệu, không phải giọng trẻ) — [Google Blog](https://blog.google/innovation-and-ai/technology/developers-tools/build-real-time-voice-applications-gemini-audio/)
- Live API: khuyên silence 500–800 ms. `prefix_padding_ms=0` có thể cắt mất đầu từ. VAD thủ công vẫn nên giữ ≥ 500 ms im lặng cuối câu — [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Prompt (best practices):
  - Thứ tự: persona → luật hội thoại → các bước gọi tool → guardrail.
  - Khóa ngôn ngữ bằng "RESPOND IN {LANG}. YOU MUST RESPOND UNMISTAKABLY IN {LANG}."
  - Đưa ví dụ nên và không nên.
  - Model làm tốt nhất với **một function call mỗi lần**.
  - Có prompt mở đầu bảo model chào trước.
  - Mỗi tool ghi rõ điều kiện gọi.
  — [Best practices](https://aistudio.google.com/docs/live-api/best-practices)
- ASR giọng trẻ nói chung:
  - SOTA dao động từ khoảng 5 % WER (dữ liệu ít ồn) tới khoảng 50 % (dữ liệu ồn) — một bài về giọng trẻ tiếng Hà Lan [arXiv 2605.28833](https://arxiv.org/pdf/2605.28833) (chỉ đọc snippet).
  - Whisper fine-tune trên dữ liệu lớp học đạt 9,2 % WER trên MyST — [CU Boulder AI Institute](https://www.colorado.edu/research/ai-institute/media/53) (chỉ đọc snippet, chưa kiểm năm).
  - Bộ CHSER (Interspeech 2025) có khoảng 200k cặp giả thuyết ASR giọng trẻ 4–14 tuổi, dùng cho sửa lỗi bằng LLM — [ISCA archive](https://www.isca-archive.org/interspeech_2025/balajishankar25_interspeech.pdf) (chỉ đọc snippet).

### Inferences
- **Trễ hiện tại**:
  - Log có `first_audio` trung vị 934 ms, p90 1,48 s, nhưng con số 2,4 s "lượt tiếng Việt" lấy từ `test_live`. Hai mốc đo có thể khác nhau (TODO thống nhất: từ lúc bé dừng nói (Silero) đến lúc gói audio đầu tiên ra loa).
  - Bộ đệm phát của bo `PRE_BUFFER=5` × 60 ms = 300 ms cộng thêm vào trễ cảm nhận.
- **Ước lượng các nguồn trễ phía server** (chưa đo riêng từng phần):
  - (1) chờ im lặng 600 ms + độ nhạy END_HIGH;
  - (2) thời gian model sinh câu;
  - (3) PRE_BUFFER 300 ms;
  - (4) đường hầm VPS + Wi-Fi.
  - VAD lai bỏ được phần lớn (1). Nếu bật thì giữ silence của server ở 600–800 ms làm lưới an toàn.
- **Giọng trẻ**:
  - `START_SENSITIVITY_LOW` giảm kích hoạt nhầm do nhạc hoặc người lớn nói, nhưng dễ bỏ sót tiếng bé nhỏ và ngắn ("dạ", "yes").
  - Nên A/B `HIGH` khi bật AEC và cổng Silero (vì Silero đã lọc nền).
  - `prefix_padding_ms` 300 giữ nguyên, vì tài liệu chỉ cảnh báo về 0.
- **Từ vựng gợi ý**: đang ≤ 100. Ưu tiên đúng từ của buổi hiện tại (khoảng 8–15 từ) + từ đáp lời tiếng Việt ("dạ", "rồi", "con không biết") + tên con vật/màu sắc của chủ đề.
  - `custom_vocabulary` nằm trong config lúc mở phiên → khi đổi bài phải mở phiên mới hoặc nối lại kèm config mới. TODO kiểm resumption có cho đổi config không.
- **40 lượt `user=''`**: chỉ xem transcription của Live là phụ (tài liệu không bảo đảm chất lượng). Có thể thêm luồng phụ 3.5 Transcribe Live chạy song song trên cùng PCM để chấm "bé có nói đúng từ không".
  - Chi phí cộng thêm khoảng 0,009 USD/phút.
  - Luồng phụ bị giới hạn 10 phút/phiên, phải nối lại.
  - Chỉ là ý tưởng, chưa thử.
- **Prompt**: hiện khoảng 4,6 kB (`prompt-teacher.md`) + 6 nhóm tool.
  - Theo best practices nên sắp lại đúng thứ tự persona → luật → tool → guardrail.
  - Thêm 2–3 ví dụ ngắn cho trường hợp bé nói sai hoặc nói nửa từ (cô nhắc lại từ đúng, khen, không chê).
  - Khai báo tool có điều kiện gọi rõ ràng.

### Gaps
- Google không đưa số trễ cho 3.8 Live (blog chỉ có "sub-second").
- Chưa có bằng chứng Live dialog (3.8) nhận `audio_stream_end` khi đang bật VAD tự động để chốt lượt sớm. Tài liệu chỉ mô tả cho Transcribe Live. Phải thử.
- Không tìm được số WER của Gemini trên giọng trẻ hoặc tiếng Việt.

---

## 3. xiaozhi-esp32-server (xinnan-tech) và backend xiaozhi khác: có gì dùng lại được

### Takeaway
- xinnan là pipeline **ASR → LLM → TTS** (MIT), không có tích hợp realtime đầu-cuối kiểu Gemini Live trong README.
- Thứ đáng học: **bộ nhớ** (mem_local_short / PowerMem), **công cụ đo hiệu năng** `performance_tester.py`, voiceprint (3D-Speaker), MCP endpoint, AEC phía server (v0.9.6).
- Edge-TTS bị Microsoft trả 403 từ 10/2026 (đã sửa ở v0.9.8). Ảnh hưởng chế độ dự phòng `run.py` của mình.

### Cited Findings
- Bản phát hành (năm suy ra là 2026):
  - v0.9.4 (03/06): gọi thiết bị-thiết bị, tool `web_search`;
  - v0.9.5 (30/06): sửa bảo mật;
  - v0.9.6 (24/07): **AEC phía server**, thiết bị 1 mic ngắt lời được; cải thiện prompt theo voiceprint;
  - v0.9.7 (29/09): plugin Home Assistant `hass_state`;
  - v0.9.8 (23/10): **sửa edge-tts 403** từ 10/2026, sửa TTS song luồng Volcano.
  — [xinnan releases](https://github.com/xinnan-tech/xiaozhi-esp32-server/releases)
- README:
  - Giao thức: WebSocket, MQTT+UDP gateway, HTTP.
  - MCP: MCP phía thiết bị, MCP phía server, giao thức MCP endpoint (接入点), MQTT đẩy lệnh MCP xuống ESP32.
  - Bộ nhớ: mem0ai (API, 1 000 lần/tháng miễn phí), **PowerMem** (tóm tắt cục bộ, OceanBase), **mem_local_short** (miễn phí), nomem, mem_report_only.
  - Intent: intent_llm, function_call, nointent.
  - VAD: SileroVAD.
  - ASR: FunASR, Sherpa, Qwen3ASRFlash, Groq, OpenAI…
  - Voiceprint qua dịch vụ voiceprint-api (3D-Speaker + MySQL).
  - Knowledge base: RAGFlow.
  - Công cụ `performance_tester.py` đo thời gian phản hồi ASR/LLM/VLLM/TTS.
  - Cảnh báo: "chưa qua đánh giá an ninh mạng, không dùng production".
  - MIT.
  — [xinnan README](https://github.com/xinnan-tech/xiaozhi-esp32-server)
- README **không** nhắc model realtime đầu-cuối (Gemini Live, Doubao realtime, Qwen Omni) — [xinnan README](https://github.com/xinnan-tech/xiaozhi-esp32-server)

### Inferences
- **Bộ nhớ dài hạn cho bé**: hiện có `learners.json` + ghim bài. Có thể học theo cách làm của mem_local_short: cuối buổi, tóm tắt bằng LLM text rẻ ("bé đã nói được từ X, còn ngại Y"), lưu theo bé, buổi sau chèn vào system instruction (vài câu).
  - Cách này cũng bù được phần ngữ cảnh mất khi sliding window cắt.
  - Không cần chép code xinnan.
- **MCP endpoint**: cầu nối tự viết tool rồi. Chỉ đáng dùng nếu muốn để tool khác (Toolhub, Home Assistant) điều khiển cô. Chưa cần.
- **performance_tester.py**: không áp dụng thẳng được (Live là một khối). Nhưng ý tưởng một script đo trễ theo từng giai đoạn thì nên làm cho cầu nối (xem mục 5).
- **AEC phía server**: báo cáo 2026-11-30 đã kết luận chỉ xét khi AEC trên bo thất bại. Không đổi.
- **Chế độ dự phòng `run.py` (xinnan + EdgeTTS)**: nếu bản ghim cũ hơn v0.9.8 thì TTS có thể đã hỏng. TODO kiểm phiên bản trong `server/runtime`.

### Gaps
- 78/xiaozhi-esp32 protocol docs: không đọc lại trong đợt này (báo cáo 2026-11-30 đã xem v2.6.0).
- Chưa tìm thấy backend xiaozhi mã nguồn mở nào khác có cầu nối Gemini Live đã chạy ổn để so (không search riêng, hết ngân sách tool).

---

## 4. Phương án thay thế / dự phòng (chỉ để tham khảo)

### Takeaway
OpenAI Realtime **đắt hơn nhiều** so với Gemini 3.8 Live: token audio ra của gpt-realtime khoảng 64 USD/1M (bên thứ ba), so với 12 USD/1M của Gemini. Ngữ cảnh lại bị tính lại ở mỗi lượt. Gemini vẫn hợp lý nhất về chi phí. Phương án dự phòng rẻ là pipeline STT → LLM text → TTS (như xinnan), đổi lại trễ cao hơn.

### Cited Findings
- OpenAI Realtime:
  - model hiện có: `gpt-realtime-2`, `gpt-realtime`, `gpt-live-1`, `gpt-realtime-whisper`, `gpt-transcribe`;
  - audio người dùng 10 token/s, audio trợ lý 20 token/s;
  - **toàn bộ hội thoại được gửi lại ở mỗi Response** (cache tự động, best-effort);
  - có `session.truncation.retention_ratio` (mặc định 1.0), `token_limits.post_instructions`.
  — [OpenAI realtime costs](https://developers.openai.com/api/docs/guides/realtime-costs)
- Giá OpenAI: trang chính chủ không ghi số trong phần đã đọc. Nguồn bên thứ ba: gpt-realtime-2.1 audio vào 32 USD/1M (cache 0,40), ra 64 USD/1M; bản mini 10/20 USD/1M. Có nguồn Azure ghi khác (24 USD/1M ra). **Chưa kiểm với trang chính chủ** — [OpenAI pricing](https://openai.com/api/pricing/); [economize.cloud](https://www.economize.cloud/resources/open-ai/pricing/gpt-realtime/)
- Gemini 3.8 Live: 3 USD/1M audio vào, 12 USD/1M audio ra (khoảng 0,005 / 0,018 USD/phút) — [Pricing](https://aistudio.google.com/docs/pricing)
- Đối tác tích hợp 3.8 Live: Agora, Fishjam, LiveKit, LangChain, Pipecat, Vercel, Vision Agents — [Google Blog](https://blog.google/innovation-and-ai/technology/developers-tools/build-real-time-voice-applications-gemini-audio/)

### Inferences
- Không nên đổi nhà cung cấp vì lý do chi phí hay độ trễ.
- Nếu cần dự phòng khi Gemini lỗi: dùng chế độ xinnan có sẵn với TTS còn sống (không dùng edge-tts bản cũ), chấp nhận trễ cao hơn.
- Pipecat / LiveKit có hỗ trợ Gemini Live. Chỉ đáng cân nhắc nếu viết lại cầu nối, không cần ngay.

### Gaps
- Chưa đọc giá chính chủ OpenAI, nên số OpenAI ở trên chỉ là tham khảo.
- Không tra các API realtime khác (Azure Voice Live, Doubao realtime, Qwen Omni realtime) do giới hạn số lần gọi tool.

---

## 5. Log và đánh giá cho gia sư giọng nói

### Takeaway
Cầu nối đã có `[LIVE-T] first_audio`, `[LIVE-METRIC]` (số lượt bé/cô, độ dài câu, số lần nhắc khi bé im), `[BARGE]`, `mic.jsonl`. Còn thiếu ba thứ:
- mốc thời gian thống nhất theo từng giai đoạn;
- đếm các sự kiện phiên (GoAway, nối lại, 1008);
- chỉ số "bé nói đúng từ mục tiêu", đo bằng transcription độc lập + chấm tay một mẫu nhỏ.

### Cited Findings
- Server có `generationComplete` (model sinh xong) và `interrupted`, dùng được làm mốc cho các chỉ số theo lượt — [Session management](https://aistudio.google.com/docs/live-api/session-management); [Capabilities](https://aistudio.google.com/docs/live-api/capabilities)
- Transcribe Live chỉ có timestamp theo câu, không theo từ — [Live transcribe](https://aistudio.google.com/docs/live-api/live-transcribe.md.txt)
- Với giọng trẻ, WER hay phạt nặng lỗi nhỏ. Có nghiên cứu dùng thêm độ đo mức ký tự (Levenshtein) hoặc sentence error rate (theo snippet tìm kiếm, chưa đọc bài đầy đủ) — [arXiv 2404.17394](https://arxiv.org/html/2404.17394v2)
- xinnan dùng `performance_tester.py` đo riêng từng tầng — [xinnan README](https://github.com/xinnan-tech/xiaozhi-esp32-server)
- Số đo trong repo (tự đo `server/runtime/live.log`, 2026-12-02):
  - 288 lượt: `first_audio` trung vị 934 ms, p90 1 481 ms;
  - 40 lượt `user=''`;
  - 9 lần `1008 client inactivity`;
  - 0 lần GoAway;
  - 110 lần "phien Live mo".
  — repo nội bộ

### Inferences
- **Thêm vào mỗi lượt** (JSONL, ví dụ `runtime/turns.jsonl`):
  - `t_user_end_local` (Silero), `t_user_end_server` (sự kiện đầu tiên sau khi gửi), `t_first_audio_out`, `t_generation_complete`;
  - `interrupted`, `tool_calls`, `lang` (vi/en theo transcription), `user_text`, `target_words_hit`.
  - Từ đó tính trung vị và p90 theo ngày, tách riêng lượt tiếng Việt và tiếng Anh, khỏi phải A/B thủ công.
- **Thêm theo phiên**:
  - `session_min`, `goaway_n`, `resume_ok_n`, `resume_fail_n`, `err_1008_n`, `empty_user_n`, ước tính phút audio vào/ra (để tính tiền).
  - Voice-tuner hiện đọc log bằng tay. Có file tổng hợp thì nhanh hơn.
- **Đánh giá ASR giọng bé**: mỗi tuần lấy khoảng 30 đoạn WAV dump (đã có cơ chế dump tự xóa sau 1 ngày, nên phải chọn trước khi bị xóa). Chấm tay "đúng từ / gần đúng / sai / không nói", so với `input_transcription`.
  - Đây là cách đo duy nhất phù hợp khi không có bộ dữ liệu giọng trẻ Việt.
  - Cần phụ huynh đồng ý (đã có `consent.json`), giữ ngắn hạn.
- **Phép thử hồi quy**:
  - phiên 45 phút giả lập (phát file giọng) để chạy qua ≥ 3 lần GoAway;
  - phiên có 3 phút im lặng giữa chừng để kiểm 1008;
  - đổi bài giữa phiên để kiểm `custom_vocabulary` và `[lesson]` sau khi nối lại.

### Gaps
- Không tìm được bộ chỉ số chuẩn công khai riêng cho "voice tutor" trẻ em (nghiên cứu cho giọng trẻ chủ yếu đo WER/SER). Các chỉ số trên do mình đề xuất, chưa có nguồn.
- Mốc bắt đầu của `first_audio` trong `bridge.py`: chưa đọc kỹ (TODO).
