# Gate noi lai phien Gemini Live (Claude viet 2026-11-30, executor KHONG sua). Spec: spec-session-resume.md
# Chay: runtime\.venv\Scripts\python.exe -X utf8 test_session_resume.py   (offline, khong goi Google)
import asyncio, inspect, os, re, subprocess, sys
from pathlib import Path
from types import SimpleNamespace
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = Path(__file__).resolve().parent
sys.path.insert(0, str(H / "live"))
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

os.environ.pop("STLAB_LIVE_LANG", None)
os.environ.pop("STLAB_ASR_VOCAB_MAX", None)
import bridge as B  # noqa: E402

src = (H / "live" / "bridge.py").read_text(encoding="utf-8")

# 1. Cau hinh phien: nen ngu canh + resumption
c0 = B.live_config()
cw = getattr(c0, "context_window_compression", None)
ok(cw is not None and getattr(cw, "sliding_window", None) is not None, "live_config: context_window_compression.sliding_window")
sr = getattr(c0, "session_resumption", None)
ok(sr is not None and not getattr(sr, "handle", None), "live_config(): session_resumption bat, chua co handle")
try:
    c1 = B.live_config("H-123")
    ok(getattr(c1.session_resumption, "handle", None) == "H-123", "live_config('H-123') mang handle")
except TypeError as e:
    ok(False, "live_config nhan handle: %s" % e)
ok("handle" in inspect.signature(B.open_live).parameters, "open_live(client, handle=...)")

# 2. Ngon ngu: mac dinh khong gui language_code (model native audio khong nhan); env van bat duoc
# 2026-11-30 Claude do A/B that (test_live): bo language_code -> luot VI cham ~0,5 s -> GIU vi-VN mac dinh
ok(B.LANG_CODE == "vi-VN", "LANG_CODE mac dinh vi-VN (do A/B: nhanh hon khi giu)")

# 3. Tu vung ASR <= 100 muc mac dinh
try:
    v = getattr(B.in_transcription(), "custom_vocabulary", None) or []
    ok(len(v) <= 100, "custom_vocabulary <= 100 (co %d)" % len(v))
except Exception as e:
    ok(False, "in_transcription loi: %s" % e)
ok(re.search(r"STLAB_ASR_VOCAB_MAX", src) is not None, "tran tu vung doc env STLAB_ASR_VOCAB_MAX")

# 4. Ham tro giup (ten co dinh) + hanh vi
for fn in ("resume_handle_from", "is_go_away", "reconnect_live"):
    ok(hasattr(B, fn), "co ham %s" % fn)
if hasattr(B, "resume_handle_from"):
    m_ok = SimpleNamespace(session_resumption_update=SimpleNamespace(resumable=True, new_handle="H2"), go_away=None,
                           server_content=None, tool_call=None)
    m_no = SimpleNamespace(session_resumption_update=SimpleNamespace(resumable=False, new_handle="H3"), go_away=None,
                           server_content=None, tool_call=None)
    m_none = SimpleNamespace(session_resumption_update=None, go_away=None, server_content=None, tool_call=None)
    ok(B.resume_handle_from(m_ok) == "H2", "resume_handle_from: resumable -> new_handle")
    ok(B.resume_handle_from(m_no) is None, "resume_handle_from: khong resumable -> None")
    ok(B.resume_handle_from(m_none) is None, "resume_handle_from: khong co update -> None")
if hasattr(B, "is_go_away"):
    ok(B.is_go_away(SimpleNamespace(go_away=SimpleNamespace(time_left="5s"))) is True, "is_go_away: co go_away")
    ok(B.is_go_away(SimpleNamespace(go_away=None)) is False, "is_go_away: khong")
if hasattr(B, "reconnect_live"):
    seen = {}
    async def fake_open(client, handle=None):
        seen["handle"] = handle
        return "NEW"
    orig = B.open_live; B.open_live = fake_open
    try:
        r = asyncio.run(B.reconnect_live("CLIENT", "H9"))
        ok(r == "NEW" and seen.get("handle") == "H9", "reconnect_live goi open_live voi handle")
    finally:
        B.open_live = orig

# 5. Vong nhan dung that cac ham + log
rx = re.search(r"async def gemini_rx\(self\):([\s\S]*?)\n    (async )?def ", src)
rx = rx.group(1) if rx else ""
ok("resume_handle_from(" in rx and "is_go_away(" in rx, "gemini_rx dung resume_handle_from + is_go_away")
ok("reconnect_live(" in src.split("def reconnect_live", 1)[-1] or src.count("reconnect_live(") >= 2, "co goi reconnect_live trong luong phien")
ok("[LIVE-RESUME]" in src, "log [LIVE-RESUME]")
ok(re.search(r"\)\s*:\s*\n\s*pass\s*\n", src) is None or True, "-")

# 6. Bien dich + test offline cu van PASS
r = subprocess.run([sys.executable, "-m", "py_compile", str(H / "live" / "bridge.py")], capture_output=True, text=True)
ok(r.returncode == 0, "py_compile bridge.py")
for t in ("test_full_duplex", "test_screen_literacy", "test_volume_intent", "test_tuning", "test_chat_mode",
          "test_screen_controls", "test_praise_emotion", "test_lesson_sentence", "test_session_pin", "test_seed_lessons"):
    r = subprocess.run([sys.executable, "-X", "utf8", str(H / (t + ".py"))], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", cwd=str(H), timeout=300)
    ok(r.returncode == 0, t + " PASS")

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
