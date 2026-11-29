# Gate sua cam ung + man chu lien tuc (Claude viet 2026-11-29, executor KHONG sua). Spec: spec-touch-lesson.md
# Chay: python check_touch.py   (sau sync.ps1 + build.ps1)
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = Path(__file__).resolve().parent
B = H / "boards" / "stlab-s3"
S = H.parent.parent / "server" / "live"
fails = []
def need(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
def body(src, sig):
    """Than ham C++/Python tu chu ky toi ham ke tiep (du de grep)."""
    i = src.find(sig)
    if i < 0: return ""
    j = src.find("\nvoid OwlEyesDisplay::", i + len(sig))
    k = src.find("\n    def ", i + len(sig)) if sig.startswith("def ") or sig.startswith("async def ") else -1
    ends = [x for x in (j, k) if x > 0]
    return src[i:min(ends)] if ends else src[i:]

sdk = read(H / "sdkconfig.stlab")
cfg = read(B / "config.h")
cc = read(B / "owl_eyes_display.cc")
hh = read(B / "owl_eyes_display.h")
board = read(B / "stlab_s3.cc")
br = read(S / "bridge.py")

# B1 PENIRQ bat
need(re.search(r"^CONFIG_XPT2046_INTERRUPT_MODE=y\s*$", sdk, re.M) is not None, "B1 sdkconfig.stlab: CONFIG_XPT2046_INTERRUPT_MODE=y")
built = Path(r"C:\xzb\s3\build\config\sdkconfig.h")
bt = read(built)
need(re.search(r"#define\s+CONFIG_XPT2046_INTERRUPT_MODE\s+1\b", bt) is not None, "B1 ban build that co CONFIG_XPT2046_INTERRUPT_MODE 1")
poll = body(cc, "void OwlEyesDisplay::PollTouch()")
need("gpio_get_level(TOUCH_IRQ_PIN)" in poll, "B1 PollTouch van gate T_IRQ")

# B2 hieu chinh raw
for n in ("TOUCH_RAW_X_MIN", "TOUCH_RAW_X_MAX", "TOUCH_RAW_Y_MIN", "TOUCH_RAW_Y_MAX"):
    need(re.search(r"#define\s+%s\s+\d+" % n, cfg) is not None, "B2 config.h co %s" % n)
    need(n in poll, "B2 PollTouch dung %s" % n)
xs = [int(v) for v in re.findall(r"#define\s+TOUCH_RAW_[XY]_(?:MIN|MAX)\s+(\d+)", cfg)]
need(len(xs) == 4 and all(0 <= v <= 4095 for v in xs), "B2 hang RAW trong 0..4095")
need("TODO" in "".join(l for l in cfg.splitlines() if "TOUCH_RAW" in l) or "[TAP]" in cfg, "B2 ghi TODO do tu log [TAP]")

# B3 chan doan stlab_tap, khong gui tu task esp_timer
need("notifications/stlab_tap" in board + cc, "B3 notification stlab_tap")
need("SendMcpMessage" not in poll and "lv_" not in poll, "B3 PollTouch khong goi SendMcpMessage/LVGL")
for h in ("vol_up", "vol_down", "next", "prev", "topic", "sleep", "card", "eyes"):
    need('"%s"' % h in cc + board, "B3 hit '%s'" % h)
tap_fn = board[board.find("stlab_tap") - 1500: board.find("stlab_tap") + 400] if "stlab_tap" in board else cc
need("kDeviceStateListening" in tap_fn or "kDeviceStateSpeaking" in tap_fn, "B3 chi gui khi kenh mo (Listening/Speaking)")

# B4 the khong tu ve mat trong phien
ct = body(cc, "void OwlEyesDisplay::CardTick(")
need(ct != "", "B4 co CardTick")
need(re.search(r"card_deadline_ms_\s*=\s*now\s*\+\s*card_timeout_ms_", ct) is not None, "B4 CardTick doi deadline")
need("kDeviceStateListening" in ct and "kDeviceStateSpeaking" in ct, "B4 doi deadline theo trang thai phien")
need("ClearCard()" in ct and "sleeping_" in ct, "B4 ngu/Wi-Fi van ve mat")

# B5 phien ban
_v = tuple(int(x) for x in read(H / "VERSION").strip().split(".")) if (H / "VERSION").exists() else ()
need(_v >= (2, 5, 2, 14), "B5 VERSION >= 2.5.2.14")

# V tran am luong 80 (Tuan chon 2026-11-29), firmware + bridge khop nhau
need(re.search(r"#define\s+STLAB_MAX_VOLUME\s+80\b", cfg) is not None, "V config.h STLAB_MAX_VOLUME 80")
need(re.search(r"^STLAB_MAX_VOLUME\s*=\s*80\b", br, re.M) is not None, "V bridge STLAB_MAX_VOLUME = 80")

# S1 timeout 3 lan
sc = body(br, "async def screen_call(")
need("TimeoutError" in sc and re.search(r">=\s*3", sc) is not None, "S1 screen_call: 3 timeout lien tiep moi tat")
need(re.search(r"=\s*0\b", sc) is not None, "S1 thanh cong dat dem ve 0")
need('"error" in r' in sc or "'error' in r" in sc, "S1 loi tool tu bo van tat ngay")
# S2 log TAP
need("notifications/stlab_tap" in br and "[TAP]" in br, "S2 bridge log [TAP]")
# S3 the dau bai
sw = body(br, "def set_lesson_words(")
need("show_word" in sw or "screen_first" in br, "S3 hien tu moi dau tien khi dat tu cua buoi")

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
