# Gate BUOI 10 PHUT (Claude viet 2026-12-02, executor KHONG sua). Khong goi API, khong mang.
# Chay: runtime\.venv\Scripts\python.exe -X utf8 test_session_10min.py
# Tuan 2026-12-02: "be chi hoc 10 phut la rat met" -> buoi tren may ~10 phut, khung: chao 1' - do lai 2' - tu moi <= 3
# (4') - choi 2' (KHONG dong tac) - goi y phu huynh + tam biet 1'. Het gio may chu tu ket thuc buoi hoc (khong ap cho
# tro chuyen tu do). Van giu "khong dong tac" (Tuan 2026-12-02).
import os
import re
import sys
from pathlib import Path

H = Path(__file__).resolve().parent
sys.path.insert(0, str(H / "live"))
errs = []


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        errs.append(msg)


import curriculum as C  # noqa: E402

# 1. Ham thuan tinh gio: None truoc phut (n-1), "wrap" tu phut n-1, "end" tu phut n
f = getattr(C, "session_time_action", None)
ok(callable(f), "curriculum.session_time_action ton tai")
ok(getattr(C, "SESSION_MINUTES", None) == 10, "SESSION_MINUTES mac dinh = 10")
if callable(f):
    ok(f(0) is None, "0 s -> None")
    ok(f(539) is None, "539 s -> None")
    ok(f(540) == "wrap", "540 s -> 'wrap' (con 1 phut)")
    ok(f(599) == "wrap", "599 s -> 'wrap'")
    ok(f(600) == "end", "600 s -> 'end'")
    ok(f(900) == "end", "900 s -> 'end'")
    ok(f(659, minutes=12) is None and f(660, minutes=12) == "wrap" and f(720, minutes=12) == "end", "minutes=12 -> wrap 660, end 720")
    ok(f(10_000, minutes=0) is None, "minutes=0 -> tat gioi han (None)")
src_c = (H / "live" / "curriculum.py").read_text(encoding="utf-8")
ok(re.search(r"STLAB_SESSION_MIN", src_c) is not None, "SESSION_MINUTES doi duoc bang bien moi truong STLAB_SESSION_MIN")

# 2. Khung buoi trong loi dan AI (ca 2 do tuoi)
for name in ("TODDLER_MODE", "OLDER_MODE"):
    t = getattr(C, name, "")
    low = t.lower()
    ok("10 minutes" in low, f"{name}: khung 10 minutes")
    ok("3-4 minutes" not in low and "about 5 minutes" not in low, f"{name}: bo khung cu 3-4 / 5 phut")
    ok("no actions" in low, f"{name}: giu NO ACTIONS (khong dong tac)")
    ok(re.search(r"at most 3 new words", low) is not None, f"{name}: toi da 3 tu moi")
    ok("review" in low, f"{name}: do lai tu buoi truoc truoc khi day tu moi")
    ok("parent" in low, f"{name}: buoc cuoi goi y phu huynh")
    ok(not re.search(r"\b(clap|wave your|touch the|point to)\b", low.replace("never ask the child to clap", "")),
       f"{name}: khong yeu cau dong tac")
ok("SINGLE WORDS" in C.TODDLER_MODE, "TODDLER_MODE giu quy tac SINGLE WORDS (2-3 tuoi)")

# 3. Cau noi: idle_watch dung session_time_action, chi buoi hoc (khong tro chuyen tu do), gui [wrap] 1 lan roi ket thuc
src_b = (H / "live" / "bridge.py").read_text(encoding="utf-8")
m = re.search(r"async def idle_watch\(self\):(.*?)\n    (?:async )?def ", src_b, re.S)
body = m.group(1) if m else ""
ok("session_time_action(" in body, "idle_watch goi session_time_action")
ok("chat_mode" in body, "idle_watch bo qua tro chuyen tu do (chat_mode)")
ok("[wrap]" in src_b, "co thong diep [wrap] (goi y phu huynh, sap het gio)")
ok("[end] Lesson time is up" in src_b, "thong diep '[end] Lesson time is up...' khi het gio (khac cau 'be xin dung')")
ok("Lesson time is up" in body or "end_request(" in body and "time" in body, "idle_watch ket thuc buoi khi het gio")
ok("IDLE_S" in body, "van giu tam dung khi im qua IDLE_S")

print("GATE " + ("PASS" if not errs else f"FAIL ({len(errs)} loi)"))
sys.exit(1 if errs else 0)
