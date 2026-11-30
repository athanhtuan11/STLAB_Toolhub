---
# Đặc tả giao việc – Claude viết 2026-11-30, executor làm. Đường dẫn tương đối tính từ claude-workspace/.
task: english-teacher-live-session-resume
cwd: maker/english-teacher/server
allow:
  - "live/bridge.py"
gate: "runtime\\.venv\\Scripts\\python.exe -X utf8 test_session_resume.py"
timeout_min: 25
max_rounds: 2
executor: agy
---

# Mục tiêu
Buổi học Cú Bông không bị đứt khi phiên Gemini Live chạm trần (âm thanh ~15 phút, mỗi kết nối ~10 phút): bật nén ngữ cảnh +
nối lại phiên (session resumption) + xử lý GoAway trong cầu nối `live/bridge.py`. Bé không phải bấm nút lại.

# Đầu vào
- `live/bridge.py`: `live_config()` (dòng ~314), `open_live()` (~500), `LiveHandle`, `LivePool`, lớp phiên có `self.live`,
  vòng nhận `gemini_rx()` (~1628, `async for msg in self.live.receive()`).
- SDK `google-genai` 2.33.0 trong `runtime/.venv`: `types.ContextWindowCompressionConfig(sliding_window=types.SlidingWindow())`,
  `types.SessionResumptionConfig(handle=...)`; tin nhắn server có `msg.session_resumption_update` (`.resumable`, `.new_handle`)
  và `msg.go_away` (`.time_left`). Tài liệu: https://ai.google.dev/gemini-api/docs/live-session (session management).
- Báo cáo `../reports/improvement-research-2026-11-30.md` mục 2.2 + đề xuất #2, #8.

# Yêu cầu
1. `live_config(handle=None)`: luôn thêm `context_window_compression=types.ContextWindowCompressionConfig(sliding_window=types.SlidingWindow())`
   và `session_resumption=types.SessionResumptionConfig(handle=handle)` (handle None vẫn bật để server gửi handle).
2. `open_live(client, handle=None)` truyền handle vào `live_config`. Phiên dự phòng của `LivePool` vẫn mở không handle như cũ.
3. Hàm cấp module, ĐÚNG tên:
   - `resume_handle_from(msg) -> str | None`: trả `msg.session_resumption_update.new_handle` khi có update, `resumable` đúng và handle khác rỗng; ngược lại `None`.
   - `is_go_away(msg) -> bool`: `getattr(msg, "go_away", None) is not None`.
   - `async def reconnect_live(client, handle)`: `return await open_live(client, handle)` (có `asyncio.wait_for` với `OPEN_TOTAL_S`).
4. Trong `gemini_rx()` (mỗi tin nhắn, trước xử lý tool_call/server_content): lưu handle mới nhất vào phiên (`self.resume_handle`);
   gặp GoAway → log `[LIVE-RESUME] goaway time_left=...`, gọi `reconnect_live(client, self.resume_handle)`, thay `self.live`
   (và handle/cm để đóng đúng) bằng kết nối mới, đóng kết nối cũ ở nền, tiếp tục nhận trên kết nối mới. KHÔNG gửi lại lời chào/bài
   (ngữ cảnh đã có trong phiên resume). Không có handle → giữ hành vi cũ (log và để phiên kết thúc như hiện tại).
5. Kết nối rơi giữa buổi (receive ném lỗi/đóng) khi phiên chưa `closed`/`ending` và có handle → thử resume **1 lần**, log
   `[LIVE-RESUME] reconnect ok|fail ...`. Đóng do "client inactivity" hoặc phiên đang kết thúc → KHÔNG resume.
6. `LANG_CODE` mặc định `""` (model native audio không nhận language code; khóa ngôn ngữ đã có trong system instruction).
   Biến môi trường `STLAB_LIVE_LANG` vẫn bật được như cũ.
7. Từ vựng ASR: `custom_vocabulary` tối đa `int(os.environ.get("STLAB_ASR_VOCAB_MAX", "100"))` mục; ưu tiên từ của bài/buổi
   hiện tại nếu hàm `asr_vocab()` có thông tin đó, không thì cắt đầu danh sách.
8. Mọi log mới dùng hàm `log()` có sẵn, tiền tố `[LIVE-RESUME]`. Không in handle đầy đủ (chỉ 8 ký tự đầu).

# Không làm
- Không sửa file khác ngoài `live/bridge.py`; không sửa test; không đổi model, VAD, prompt, âm lượng, BargeGate, giao thức với bo.
- Không khởi động lại máy chủ, không chạy task Windows, không gọi Google thật trong test.
- Không đưa khóa API/handle vào file.

# Tiêu chí PASS
- Gate exit 0 (gồm 10 test offline cũ).
- Claude tự đọc diff: thay `self.live` an toàn khi đang gửi âm thanh (task gửi đọc `self.live` mới), đóng kết nối cũ không chặn vòng nhận.
