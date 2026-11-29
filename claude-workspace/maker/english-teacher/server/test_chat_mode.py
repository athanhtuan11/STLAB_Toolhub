# Gate doi che do bang giong: free (tro chuyen tu do) <-> lesson. Chay: runtime\.venv\Scripts\python.exe -X utf8 test_chat_mode.py
import asyncio, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "live"))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

from intent import parse_chat_mode, parse_volume_intent   # noqa: E402
import bridge   # noqa: E402

for t in ("trò chuyện tự do", "tro chuyen tu do di co", "nói chuyện tự do", "chế độ tự do", "không học nữa", "khong hoc nua", "chơi thôi",
          "con không học bài nữa", "không học tiếp"):
    ok(parse_chat_mode(t) == "free", f"free: {t}")
for t in ("học bài", "hoc bai di co", "quay lại bài", "quay lai bai", "học tiếp", "hoc tiep"):
    ok(parse_chat_mode(t) == "lesson", f"lesson: {t}")
for t in ("mở to lên", "mo to", "học", "con học giỏi", "tự do", "chơi", "nhỏ lại", "mở nhạc", "", "good morning cô ơi", "trò chuyện"):
    ok(parse_chat_mode(t) is None, f"khong bat nham: '{t}'")
ok(parse_volume_intent("trò chuyện tự do") is None, "lenh che do khong bi nham thanh am luong")

class FakeLive:
    def __init__(self): self.sent = []
    async def send_client_content(self, turns, turn_complete=True):
        self.sent.append(turns.parts[0].text)

def mk():
    s = object.__new__(bridge.Session)
    s.chat_mode, s.lesson_last, s.pending_lesson = "lesson", None, None
    s.nudge_task, s.silent_n, s.ending, s.closed, s.finishing = None, 0, False, False, False
    s.tts_on = s.gen_open = s.dev_on = False
    s.last_speech = s.heard_at = 0.0
    s.m_silence = 0
    s.live = FakeLive()
    return s

async def main():
    s = mk()
    await s.send_lesson("[lesson] Learner: ban Meo. Teach colors.")
    ok(len(s.live.sent) == 1 and s.lesson_last.startswith("[lesson]"), "lesson: [lesson] duoc gui")
    s.live.sent.clear()
    r = await s.set_chat_mode("free", "giong")
    ok(r["ok"] and s.chat_mode == "free" and len(s.live.sent) == 1 and "free chat" in s.live.sent[0] and "play_music" in s.live.sent[0], "free (giong): gui 1 tin he thong tu do")
    s.live.sent.clear()
    await s.send_lesson("[lesson] Learner: x. New lesson.")
    await s.send_lesson("[switch] The child asked to change.")
    ok(s.live.sent == [], "free: KHONG gui [lesson]/[switch]")
    t0 = time.time()
    await s.nudge_watch(time.time())
    ok(s.silent_n == 0 and s.m_silence == 0 and not s.live.sent and time.time() - t0 < 0.5, "free: khong nhac be")
    r = await s.set_chat_mode("free", "gemini")
    ok(r.get("note") and not s.live.sent, "free lap lai: khong gui lai")
    r = await s.set_chat_mode("lesson", "giong")
    ok(s.chat_mode == "lesson" and len(s.live.sent) == 1 and "[switch]" in s.live.sent[0] and "[lesson mode]" in s.live.sent[0],
       "lesson: gui lai [lesson] hien tai")
    s.silent_n = 1
    s.live.sent.clear()
    r = await s.set_chat_mode("free", "gemini")
    ok(r["ok"] and "instruction" in r and not s.live.sent, "gemini: huong dan nam trong ket qua tool, khong gui them tin")
    ok((await s.set_chat_mode("abc", "gemini"))["ok"] is False, "mode sai -> loi")
    # mode_local qua in_buf
    s2 = mk(); s2.mode_local_done = False; s2.in_buf = "Cô ơi mình trò chuyện tự do nhé"
    await s2.mode_local()
    ok(s2.chat_mode == "free" and s2.mode_local_done, "mode_local bat tu in_buf")
    s3 = mk(); s3.mode_local_done = False; s3.in_buf = "mở to lên"
    await s3.mode_local()
    ok(s3.chat_mode == "lesson", "mode_local khong bat 'mo to'")
    ok(s3.chat_mode == "lesson", "phien moi mac dinh lesson")
asyncio.run(main())
ok(any(t["name"] == "set_chat_mode" for t in bridge.CHAT_TOOLS), "co tool set_chat_mode")
print("\nTONG: " + ("PASS" if not fails else f"FAIL {len(fails)}"))
sys.exit(1 if fails else 0)
