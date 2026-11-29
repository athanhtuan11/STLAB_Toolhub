# Gate 2.5.2.14 phan MAY CHU (S1 timeout 3 lan, S2 log [TAP], S3 tu dau bai). Bat ma gia.
# Chay: runtime\.venv\Scripts\python.exe -X utf8 test_screen_touchfix.py
import asyncio, os, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "live"))
os.environ["STLAB_LEARNERS_PATH"] = str(Path(tempfile.mkdtemp(prefix="stlab-tf-")) / "learners.json")
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

import bridge   # noqa: E402

def mk():
    s = object.__new__(bridge.Session)
    s.screen_ok = True
    s.lesson_words, s.lesson_new, s.stickers_done = [], [], False
    s.screen_tasks = set()
    s.calls = []
    return s

async def main():
    # S1: timeout -> chi tat sau 3 lan lien tiep; thanh cong dat lai dem
    s = mk()
    mode = {"v": "timeout"}
    async def fake_mcp(method, params=None):
        s.calls.append(params["name"])
        if mode["v"] == "timeout": raise asyncio.TimeoutError()
        if mode["v"] == "error": return {"error": "unknown tool"}
        return {"result": True}
    s.mcp_call = fake_mcp
    await s.screen_call("self.screen.show_word", {"word": "cat"})
    await s.screen_call("self.screen.show_word", {"word": "cat"})
    ok(s.screen_ok, "S1 2 timeout chua tat man")
    mode["v"] = "ok"
    ok(await s.screen_call("self.screen.show_word", {"word": "cat"}) is True and s.screen_timeouts == 0, "S1 thanh cong dat dem ve 0")
    mode["v"] = "timeout"
    for _ in range(2): await s.screen_call("self.screen.show_word", {"word": "cat"})
    ok(s.screen_ok, "S1 sau khi reset, 2 timeout nua van chua tat")
    await s.screen_call("self.screen.show_word", {"word": "cat"})
    ok(not s.screen_ok, "S1 3 timeout lien tiep -> tat man")
    s = mk(); s.mcp_call = fake_mcp; mode["v"] = "error"
    await s.screen_call("self.screen.show_word", {"word": "cat"})
    ok(not s.screen_ok, "S1 error tu bo -> tat ngay")

    # S2: log [TAP], khong chen Gemini
    s = mk()
    logs = []
    orig = bridge.log
    bridge.log = lambda m, *a, **k: logs.append(str(m))
    try:
        s.screen_tap({"x": 10, "y": 20, "rx": 1000, "ry": 2000, "z": 300, "hit": "vol_up"})
        s.screen_tap(None); s.screen_tap("x")
    finally:
        bridge.log = orig
    ok(len(logs) == 1 and "[TAP]" in logs[0] and "10,20" in logs[0] and "raw 1000,2000" in logs[0] and "hit=vol_up" in logs[0], "S2 log [TAP] day du, params sai bo qua")

    # S3: dat tu cua buoi lan dau -> show_word tu moi dau tien, 1 lan / phien
    s = mk()
    async def fake_mcp2(method, params=None):
        s.calls.append((params["name"], params["arguments"])); return {"result": True}
    s.mcp_call = fake_mcp2
    s.set_lesson_words(new=["cat", "dog"], review=["sun"])
    await asyncio.sleep(0.05)
    ok(s.calls == [("self.screen.show_word", {"word": "cat"})], "S3 show_word tu moi dau tien: %r" % (s.calls,))
    s.set_lesson_words(new=["pig"])
    await asyncio.sleep(0.05)
    ok(len(s.calls) == 1, "S3 chi 1 lan / phien")
    s = mk(); s.screen_ok = False; s.mcp_call = fake_mcp2
    s.set_lesson_words(new=["cat"]); await asyncio.sleep(0.02)
    ok(s.calls == [], "S3 khong man -> khong goi")

asyncio.run(main())
print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
