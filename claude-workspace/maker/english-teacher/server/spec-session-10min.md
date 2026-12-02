---
task: english-teacher-session-10min
cwd: maker/english-teacher/server
allow:
  - "live/curriculum.py"
  - "live/bridge.py"
gate: "runtime\\.venv\\Scripts\\python.exe -X utf8 test_session_10min.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_curriculum.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_seed_lessons.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_session_resume.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_session_pin.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_roadmap.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_topic.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_switch.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_lesson_advance.py && runtime\\.venv\\Scripts\\python.exe -X utf8 test_tuning.py"
timeout_min: 20
max_rounds: 2
executor: auto
---

# Mục tiêu
Tuan 2026-12-02: bé chỉ học ~10 phút là mệt → buổi học trên máy Cú Bông (cầu nối Gemini Live) có khung 10 phút và
máy chủ tự kết thúc buổi khi hết giờ. Giữ "không động tác" (Tuan chốt lại 2026-12-02).

# Đầu vào
- `live/curriculum.py`: hằng `TODDLER_MODE` (2–3 tuổi), `OLDER_MODE` (4–5 tuổi) – lời dẫn khung buổi gửi cho Gemini.
- `live/bridge.py`: `Session.idle_watch()` (vòng 2 s, tạm dừng khi im quá `IDLE_S`), `Session.end_request()` (gửi
  `[end]` chào tạm biệt rồi đóng), `Session.send_lesson(text)`, `self.t_open` (giờ mở phiên), `self.chat_mode`
  ("lesson" | "free" = trò chuyện tự do), `self.tts_on`.
- Gate `test_session_10min.py` (Claude viết, KHÔNG sửa) + các test cũ trong lệnh gate phải vẫn PASS.

# Yêu cầu
1. `live/curriculum.py`:
   - `SESSION_MINUTES = int(os.environ.get("STLAB_SESSION_MIN", "10"))` (import os nếu chưa có).
   - Hàm thuần `session_time_action(elapsed_s, minutes=None)`: `minutes` None → `SESSION_MINUTES`; `minutes <= 0` → luôn
     `None` (tắt giới hạn); `elapsed_s >= minutes*60` → `"end"`; `elapsed_s >= (minutes-1)*60` → `"wrap"`; còn lại `None`.
   - Viết lại PHẦN KHUNG BUỔI đầu của `TODDLER_MODE` và `OLDER_MODE` (giữ nguyên các quy tắc khác: NO ACTIONS, SINGLE WORDS
     của TODDLER, PRONUNCIATION, giới hạn câu, show_pick của OLDER…). Khung chung, tiếng Anh, có đủ các cụm (gate kiểm
     chữ thường): "session frame 10 minutes", "review", "at most 3 new words", "parent", "no actions":
     (1) ~1 phút: chào ngắn bằng tên bé + 1 câu chant chào; (2) ~2 phút: review 2–3 words from the previous session, one at a
     time, with the picture; (3) ~4 phút: at most 3 new words, say the word, child repeats; one word from the child = success;
     if unclear, praise the try ("bé đã thử"), invite again at most once, then move on; (4) ~2 phút: a short chant or a
     choice riddle with the words – listening and speaking only, NO ACTIONS (never ask to clap, wave, touch, point, show
     fingers); (5) last minute: when you receive a [wrap] message, say ONE short Vietnamese sentence suggesting the parent
     ask the child the new words again at home; then wait for [end] to say goodbye. Never end the session yourself.
   - Không thêm từ "clap", "wave your", "touch the", "point to" ở dạng yêu cầu (chỉ được nằm trong câu cấm "never ask the
     child to clap, ...").
2. `live/bridge.py` – `idle_watch()`:
   - Import `session_time_action` từ curriculum (như các import curriculum khác).
   - Mỗi vòng: nếu `self.chat_mode != "free"` thì `act = session_time_action(time.time() - self.t_open)`:
     - `"wrap"` lần đầu (cờ `self.wrap_sent`): `await self.send_lesson("[wrap] One minute left. Say ONE short Vietnamese sentence suggesting the parent ask the child today's new words again at home. Do NOT say goodbye yet.")`, log `[SESSION] wrap`.
     - `"end"` khi `not self.tts_on`: log `[SESSION] het gio`, gọi kết thúc buổi bằng thông điệp
       `"[end] Lesson time is up. Say one short warm goodbye (Vietnamese + 'bye bye'), praise the child, no questions."`
       (thêm tham số tùy chọn cho `end_request(msg=None)`; mặc định giữ câu cũ "The child wants to stop now…"), rồi `return`.
   - Giữ nguyên nhánh IDLE_S hiện có.
   - Khởi tạo `self.wrap_sent = False` cùng chỗ khởi tạo `self.t_open`.

# Không làm
- Không sửa test, không sửa firmware, `lessons-seed/`, `units.yaml`, giáo án lớp 30 phút.
- Không đổi IDLE_S, không đổi luồng trò chuyện tự do, không gọi API thật.

# Tiêu chí PASS
- Lệnh gate exit 0 (gate mới + 9 test cũ).
- Claude tự đọc diff: khung buổi đúng 5 bước, không yêu cầu động tác, [wrap] chỉ gửi 1 lần.
