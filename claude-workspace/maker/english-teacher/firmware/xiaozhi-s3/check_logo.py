# Gate logo STLab tren man Cu Bong - phuong an B (Claude viet 2026-11-30, executor KHONG sua). Spec: spec-logo.md
# Chay: python check_logo.py   (sau sync.ps1 + build.ps1)
import hashlib, re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = Path(__file__).resolve().parent
B = H / "boards" / "stlab-s3"
fails = []
def need(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""

# 0. Du lieu logo sinh tu dong, khong bi sua tay (chay lai script -> giong het)
hdr_p, img_p = B / "stlab_logo.h", B / "stlab_logo_img.c"
before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (hdr_p, img_p) if p.exists()}
r = subprocess.run([sys.executable, str(H / "assets" / "make_logo_assets.py")], capture_output=True, text=True)
need(r.returncode == 0, "make_logo_assets.py chay duoc")
after = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in (hdr_p, img_p) if p.exists()}
need(len(before) == 2 and before == after, "stlab_logo.h + stlab_logo_img.c dung ban sinh tu dong (khong sua tay)")
hdr, img = read(hdr_p), read(img_p)
macros = dict(re.findall(r"#define\s+(STLAB_LOGO_\w+)\s+(\S+)", hdr))

# 1. Ma dung du lieu logo
eyes_cc = read(B / "owl_eyes_display.cc"); eyes = eyes_cc + "\n" + read(B / "owl_eyes_display.h")
pic = read(B / "owl_pic.cc") + read(B / "owl_pic.h")
need('#include "stlab_logo.h"' in eyes, "owl_eyes_display include stlab_logo.h")
for n in ("stlab_owl_head", "stlab_wordmark", "stlab_wordmark_sm", "stlab_tagline"):
    need(re.search(r"&\s*%s\b" % n, eyes) is not None, "dung anh %s" % n)
USE = ["HEAD_X", "HEAD_Y", "WORD_X", "WORD_Y", "WORD_SM_X", "WORD_SM_Y", "TAG_X", "TAG_Y", "EYE_X0", "EYE_X1", "EYE_Y",
       "EYE_R", "RING_R", "EYE_SCALE", "HEAD_HEX", "RING_HEX", "WAKE_MS", "FADE_MS"]
for m in USE:
    need(("STLAB_LOGO_" + m) in eyes, "dung macro STLAB_LOGO_%s (khong tu dat so)" % m)
for m in ("HEAD_X", "HEAD_Y", "WORD_X", "WORD_Y", "WORD_SM_X", "WORD_SM_Y"):
    v = macros.get("STLAB_LOGO_" + m)
    need(v is not None and re.search(r"(?<![\w.])%s(?![\w.])" % re.escape(v), "\n".join(
        l for l in eyes_cc.splitlines() if "logo" in l.lower() or "word" in l.lower())) is None,
         "khong viet cung so %s = %s tren dong logo" % (m, v))
need("lv_image_set_src" in pic and "lv_image_set_src" not in eyes, "anh tao qua owl_pic (khong lv_image_set_src trong owl_eyes_display)")

# 2. Trang thai (spec muc 2)
need("kLookBoot" in eyes, "co kLookBoot")
wl = re.search(r"WantedLook\(\)\s*const\s*\{([\s\S]*?)\n\}", eyes_cc)
wl = wl.group(1) if wl else ""
need(re.search(r"kDeviceStateStarting:[\s\S]{0,120}?kDeviceStateActivating:\s*return\s+kLookBoot", wl) is not None
     or re.search(r"kDeviceStateActivating:[\s\S]{0,120}?kDeviceStateStarting:\s*return\s+kLookBoot", wl) is not None,
     "Starting/Activating -> kLookBoot")
need(re.search(r"kDeviceStateConnecting:[\s\S]{0,80}?return\s+kLookThink", wl) is not None, "Connecting van -> kLookThink")
need("lv_obj_set_style_image_opa" in eyes, "Sleep: image_opa (logo mo)")
need("lv_obj_set_style_image_recolor" in eyes, "Error: image_recolor xam")
need(re.search(r"\b(ring)\b", eyes) is not None, "Eye co vanh kem ring")
need(re.search(r"STLAB_LOGO_WAKE_MS", eyes) is not None and ("lv_anim_set_duration" in eyes or "lv_anim_set_time" in eyes
     or re.search(r"StartAnim\([^;]*STLAB_LOGO_WAKE_MS", eyes) is not None), "anim thuc day dung STLAB_LOGO_WAKE_MS")
need(re.search(r"\)\s*(const\s*)?(override\s*)?\{\s*\}", eyes) is None, "khong co khoi lenh rong")

# 3. Version + build that + anh nam trong ban build
_v = tuple(int(x) for x in read(H / "VERSION").strip().split(".")) if (H / "VERSION").exists() else ()
need(_v >= (2, 5, 2, 16), "VERSION >= 2.5.2.16")
bin_ = H / "build-src" / "build" / "xiaozhi.bin"
srcs = [B / "owl_eyes_display.cc", B / "owl_pic.cc", img_p, H / "VERSION"]
need(bin_.exists() and all(s.exists() and bin_.stat().st_mtime > s.stat().st_mtime for s in srcs), "xiaozhi.bin moi hon ma nguon + anh logo")
blog = read(H / "build.log")
need(bool(blog) and "error:" not in blog, "build.log khong loi bien dich")
m = re.search(r"stlab_wordmark_map\[\d+\]\s*=\s*\{([\s\S]*?)\};", img)
if m and bin_.exists():
    data = bytes(int(x, 16) for x in re.findall(r"0x([0-9A-F]{2})", m.group(1)))
    probe = data[len(data) // 3: len(data) // 3 + 48]
    need(probe in bin_.read_bytes(), "du lieu anh chu STLAB co trong xiaozhi.bin (da link that)")
else:
    need(False, "doc duoc stlab_wordmark_map + xiaozhi.bin")

# 4. Gate cu van PASS
for g in ("check_display.py", "check_lesson.py", "check_touch.py", "check_literacy.py"):
    r = subprocess.run([sys.executable, str(H / g)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    need(r.returncode == 0, g + " PASS" + ("" if r.returncode == 0 else ": " + " | ".join(l for l in r.stdout.splitlines() if l.startswith("FAIL"))[:400]))

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
