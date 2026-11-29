# Gate nut dieu khien tren man (firmware 2.5.2.13) phan MAY CHU. Bat ma gia: kiem hanh vi that cua screen_control.
# Chay: runtime\.venv\Scripts\python.exe -X utf8 test_screen_controls.py
import asyncio, os, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "live"))
os.environ["STLAB_LEARNERS_PATH"] = str(Path(tempfile.mkdtemp(prefix="stlab-ctl-")) / "learners.json")   # khong cham du lieu that
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

import bridge   # noqa: E402

class FakeLive:
    def __init__(self): self.sent = []
    async def send_client_content(self, turns, turn_complete=True):
        self.sent.append(turns.parts[0].text)

def mk():
    s = object.__new__(bridge.Session)
    s.chat_mode, s.lesson_last, s.pending_lesson = "lesson", None, None
    s.ending, s.closed, s.finishing = False, False, False
    s.tts_on = s.gen_open = s.dev_on = False
    s.nick, s.dev_mode, s.device_id = "thỏ", False, "AA:BB:CC:DD:EE:01"
    s.cur_lid = None
    s.vol_last, s.vol_local_t, s.vol_gem_t = None, 0.0, 0.0
    s.lesson_words, s.lesson_new, s.stickers_done = [], [], False
    s.live = FakeLive()
    s.ended = 0
    async def fake_end(): s.ended += 1; s.ending = True
    s.end_request = fake_end
    return s

async def main():
    # hang so
    ok(bridge.CTRL_ACTIONS == ("next", "prev", "topic", "volume", "sleep"), "5 action: next prev topic volume sleep")
    ok(bridge.STLAB_MAX_VOLUME == 80, "tran am luong 80")
    ok(set(bridge.CTRL_TOPICS) == {"hello", "family", "colours", "animals", "food", "outside"}, "6 the chu de")
    # volume: dong bo, kep 80, chong Gemini ghi de
    s = mk()
    await s.screen_control({"action": "volume", "level": 30})
    ok(s.vol_last == 30 and time.time() - s.vol_local_t < 1, "volume 30: vol_last + vol_local_t (chong Gemini ghi de 4 s)")
    await s.screen_control({"action": "volume", "level": 90})
    ok(s.vol_last == 80, "volume 90 -> kep 80")
    await s.screen_control({"action": "volume", "level": -5})
    ok(s.vol_last == 0, "volume -5 -> kep 0")
    r = await s.do_volume("set_volume", {"level": 80})   # Gemini goi ngay sau tay cham: phai bi chan
    ok(r.get("note") == "already applied", "Gemini ghi de trong 4 s bi bo qua")
    await s.screen_control({"action": "volume", "level": "x"})
    ok(s.vol_last == 0, "level sai kieu bi bo qua")
    ok(s.live.sent == [], "volume khong gui tin cho Gemini")
    # action la / params sai: im lang
    await s.screen_control({"action": "format-disk"}); await s.screen_control(None); await s.screen_control("x")
    ok(s.live.sent == [] and s.ended == 0, "action la / params sai -> bo qua")
    # sleep
    s = mk()
    await s.screen_control({"action": "sleep"})
    ok(s.ended == 1, "sleep -> end_request (ket thuc phien nhu giu nut 5 s)")
    await s.screen_control({"action": "sleep"})
    ok(s.ended == 1, "sleep lan 2 khi dang ket thuc -> khong lap")
    # next / prev
    s = mk(); s.cur_lid = None
    await s.screen_control({"action": "next"})
    ok(len(s.live.sent) == 1 and s.live.sent[0].startswith("[switch]") and s.cur_lid, "next -> gui [switch] + dat bai moi (%s)" % s.cur_lid)
    first = s.cur_lid
    await s.screen_control({"action": "next"})
    ok(s.cur_lid != first and len(s.live.sent) == 2, "next lan 2 sang bai tiep theo (%s)" % s.cur_lid)
    second = s.cur_lid
    await s.screen_control({"action": "prev"})
    ok(s.cur_lid == first and len(s.live.sent) == 3, "prev quay ve bai truoc")
    ok(first == "s1-u2-my-family", "next tu bai dau s1-u1 -> s1-u2 (thu tu tu nhien, khong u10) (%s)" % first)
    s.cur_lid = "s1-u1-hello"
    await s.screen_control({"action": "prev"})
    ok(s.cur_lid == "s1-u1-hello", "prev o bai dau -> o lai bai dau (kep)")
    ok(len(s.lesson_words) > 0, "tu cua bai moi vao man chu viet (lesson_words)")
    # next khong ghim, khong doi hoc ho so
    ok(bridge.CUR.pin_info(s.device_id) is None, "next/prev KHONG ghim bai")
    # topic
    s = mk()
    await s.screen_control({"action": "topic", "arg": "animals"})
    ok(len(s.live.sent) == 1 and "[switch]" in s.live.sent[0] and "Animals" in s.live.sent[0], "topic animals -> [switch] chu de Animals")
    ok((s.cur_lid or "").endswith("animals") or "animals" in (s.cur_lid or ""), "topic animals nhay toi bai animals (%s)" % s.cur_lid)
    s = mk()
    await s.screen_control({"action": "topic", "arg": "../../etc"})
    ok(s.live.sent == [], "topic la -> bo qua")
    # khong co phien / dang ket thuc: khong gui
    s = mk(); s.live = None
    await s.screen_control({"action": "next"})
    ok(s.cur_lid is None, "chua co phien Gemini -> next bo qua")
    s = mk(); s.ending = True
    await s.screen_control({"action": "topic", "arg": "food"})
    ok(s.live.sent == [], "dang ket thuc -> khong doi chu de")
    # chuoi hoa bridge doc notification
    src = (HERE / "live" / "bridge.py").read_text(encoding="utf-8")
    ok("notifications/stlab_control" in src and "self.screen_control(" in src and "[CTRL]" in src, "bridge doc notifications/stlab_control + log [CTRL]")

asyncio.run(main())
print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
