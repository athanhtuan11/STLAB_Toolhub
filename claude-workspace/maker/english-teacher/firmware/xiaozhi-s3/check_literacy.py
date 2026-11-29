# Gate man chu viet phan BO (Claude viet 2026-11-28, executor KHONG sua). Spec: spec-literacy.md
# Chay: python check_literacy.py   (sau sync.ps1 + build.ps1)
import re, subprocess, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
H = Path(__file__).resolve().parent
B = H / "boards" / "stlab-s3"
A = H / "assets"
fails = []
def need(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)
def read(p):
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""

board = read(B / "stlab_s3.cc")
eyes = read(B / "owl_eyes_display.cc") + read(B / "owl_eyes_display.h")
allsrc = board + eyes + "".join(read(p) for p in B.glob("*.cc") if p.name not in ("stlab_s3.cc", "owl_eyes_display.cc"))
cfg = read(B / "config.h")

# 1. Tool MCP tren bo + notification
for t in ("self.screen.show_word", "self.screen.show_pick", "self.screen.show_letter", "self.screen.show_stickers", "self.screen.clear"):
    need(f'"{t}"' in board, "AddTool " + t)
need("AddTool" in board, "dung McpServer AddTool")
need("notifications/stlab_touch" in allsrc and "SendMcpMessage" in allsrc, "cham -> SendMcpMessage notifications/stlab_touch")
for k in ('\\"screen\\"', '\\"word\\"', '\\"correct\\"'):
    need(k in allsrc or k.replace('\\"', '"') in allsrc, "notification co truong " + k.replace('\\', ''))

# 2. Mau / hinh hoc theo mockup
for c in ("FFF3DF", "22304A", "FF8A3D", "5BD27A", "5A6273", "FFC83D"):
    need(re.search(c, eyes, re.I) is not None, "mau the #" + c)
for n in ("26", "134", "186", "17", "18"):
    need(re.search(r"\b%s\b" % n, eyes) is not None, "so mockup %s px" % n)
need(re.search(r"\b8000\b", eyes) is not None and re.search(r"\b15000\b", eyes) is not None, "tu ve mat 8 s (B: 15 s)")
need(re.search(r"\b220\b", eyes) is not None, "gach chan ~220 ms/chu")
need(re.search(r"\b400\b", allsrc) is not None, "chong doi 400 ms")
for k in ("TOUCH_SWAP_XY", "TOUCH_MIRROR_X", "TOUCH_MIRROR_Y"):
    need(re.search(r"#define\s+%s\s+(true|false|0|1)\b" % k, cfg) is not None, k + " trong config.h")
need("GetAssetData" in eyes, "doc hinh tu assets (GetAssetData, mmap)")

# 3. Phong Andika
fonts = list(B.glob("*andika*")) + list(B.glob("*Andika*"))
need(len(fonts) >= 3, "3 file phong Andika C trong boards/stlab-s3 (52/34/120) – co %d" % len(fonts))
need(any("52" in p.name for p in fonts) and any("34" in p.name for p in fonts) and any("120" in p.name for p in fonts), "co du co 52/34/120")
need((A / "fonts" / "OFL.txt").exists(), "assets/fonts/OFL.txt (giay phep Andika)")

# 4. Hinh Twemoji
mp = read(A / "pic-map.yaml"); mk = read(A / "make_pics.py")
need("twemoji@14.0.2" in mk and "72x72" in mk, "make_pics.py tai Twemoji 14.0.2 72x72 (ghim ban)")
need("ROADMAP.md" in mk, "make_pics.py doc tu tu lessons-seed/ROADMAP.md")
entries = re.findall(r"^\s*([a-z][a-z \-']*)\s*:\s*(\S+)", mp, re.M)
need(len(entries) >= 250, "pic-map.yaml >= 250 tu (co %d)" % len(entries))
for w, code in (("cat", "1f431"), ("dog", "1f436"), ("apple", "1f34e")):
    need(any(e[0].strip() == w and code in e[1].lower() for e in entries), f"pic-map: {w} -> {code}")
pics = list((A / "pics").glob("*.bin"))
need(len(pics) >= 150, "assets/pics/*.bin sinh ra >= 150 (co %d)" % len(pics))
gi = read(H / ".gitignore") + read(A / ".gitignore")
need("pics" in gi and ".cache" in gi, ".gitignore co assets/pics + .cache")
pat = "\n".join(read(p) for p in sorted((H / "patches").glob("*.patch")))
need("DEFAULT_ASSETS_EXTRA_FILES" in pat and "stlab" in pat.lower(), "patch dua hinh vao assets bang DEFAULT_ASSETS_EXTRA_FILES")
need("make_pics.py" in read(H / "sync.ps1"), "sync.ps1 chay make_pics.py")
need("Twemoji" in read(H / "README.md") and "CC BY 4.0" in read(H / "README.md"), "README ghi cong Twemoji CC BY 4.0")


# 4b. An toan luong/RAM duong ve the (2026-11-29, nghi crash 2.5.2.5-2.5.2.8)
def body(src, sig):
    i = src.find(sig)
    if i < 0:
        return ""
    j = src.find(chr(10) + "}" + chr(10), i)
    return src[i:j if j > 0 else len(src)]
ecc = read(B / "owl_eyes_display.cc")
for fn in ("ShowWordCard", "ShowPickCards", "ShowLetterCard", "ShowStickers", "ClearCard", "HandleCardTouch"):
    b = body(ecc, "void OwlEyesDisplay::%s(" % fn)
    k = b.find("DisplayLockGuard")
    first = re.search(r"\blv_\w+\(|BeginCard\(|ClearCardObjects\(", b)
    need(k >= 0 and (first is None or k < first.start()), fn + ": DisplayLockGuard truoc moi lenh lv_* / BeginCard")
pt = body(ecc, "void OwlEyesDisplay::PollTouch(")
need("HandleCardTouch(" not in pt and "pending_touch_" in pt, "PollTouch (task esp_timer stack nho) khong goi LVGL, chi ghi pending_touch_")
need("pending_touch_.exchange" in body(ecc, "void OwlEyesDisplay::Tick("), "Tick xu ly pending_touch_ o task LVGL")
need("kMaxWordLen" in body(ecc, "std::string CleanWord("), "CleanWord gioi han do dai tu")
ap = body(ecc, "bool OwlEyesDisplay::AddPic(")
need("MALLOC_CAP_SPIRAM" in ap and "pix <= 20000" in ap and "pic_n_ >= 4" in ap, "AddPic: bo dem anh uu tien PSRAM, RAM noi chi cho hinh nho, toi da 4 hinh")
need("hd.w > 128" in ap and "size < sizeof(hd) + pix" in ap and "ptr == nullptr" in ap, "AddPic: kiem null/kich thuoc/dinh dang truoc khi doc assets")
need("lv_obj_clean" in body(ecc, "void OwlEyesDisplay::ClearCardObjects(") and "lv_image_cache_drop" in body(ecc, "void OwlEyesDisplay::ClearCardObjects(") and "heap_caps_free" in body(ecc, "void OwlEyesDisplay::ClearCardObjects("), "ClearCardObjects: xoa object -> bo cache -> moi giai phong bo dem")
need("all.resize(200)" in board, "show_stickers cat chuoi words <= 200 ky tu")

# 4c. Nut dieu khien tren man (2.5.2.13, mockup design/make_screen_controls.py; Claude viet 2026-11-29)
ehh = read(B / "owl_eyes_display.h")
for k in ("kCtlVolUp", "kCtlVolDown", "kCtlNext", "kCtlTopic", "kCtlPrev", "kCtlSleep", "kCtlPlay", "kCtlYes", "kCtlNo"):
    need(k in ehh, "nut " + k)
for fn in ("BuildControls", "ApplyControls", "ControlTick", "HandleTouch", "HandleControlTouch", "HandleOverlayTouch",
           "ChangeVolume", "ShowVolOverlay", "HideVolOverlay", "StartHold", "CancelHold", "OpenConfirm", "OpenTopics",
           "BeginOverlay", "CloseOverlay", "ClearOverlayObjects", "LoadOvPic", "SetVolSegs", "FlashButton"):
    b = body(ecc, "void OwlEyesDisplay::%s(" % fn) or body(ecc, "bool OwlEyesDisplay::%s(" % fn)
    need(len(b.splitlines()) >= 5, fn + ": co than ham that (>= 5 dong)")
    if fn not in ("BuildControls", "BeginOverlay", "ClearOverlayObjects", "LoadOvPic"):   # 4 ham nay chi goi tu ham da khoa / SetupUI
        k = b.find("DisplayLockGuard")
        first = re.search(r"lv_\w+\(", b)
        need(k >= 0 and (first is None or k < first.start()), fn + ": DisplayLockGuard truoc moi lenh lv_*")
need("DisplayLockGuard" in body(ecc, "void OwlEyesDisplay::SetupUI("), "SetupUI giu khoa khi BuildControls")
pt = body(ecc, "void OwlEyesDisplay::PollTouch(")
need(not re.search(r"\blv_\w+\(|DisplayLockGuard|HandleTouch\(|HandleControlTouch\(|ChangeVolume\(|OpenConfirm\(|OpenTopics\(|ApplyLook\(", pt),
     "PollTouch khong goi LVGL / ham ve / ChangeVolume (chi ghi atomic)")
need("touch_now_" in pt and "pending_touch_" in pt and "last_tap_ms_" in pt, "PollTouch ghi touch_now_ + pending_touch_ + debounce")
need(re.search(r"#define\s+STLAB_TOUCH_DEBOUNCE_MS\s+300\b", cfg) is not None, "debounce 300 ms")
need(re.search(r"#define\s+STLAB_VOL_STEP\s+10\b", cfg) is not None and re.search(r"#define\s+STLAB_MAX_VOLUME\s+80\b", cfg) is not None,
     "buoc am luong 10, tran 80 (Tuan 2026-11-29)")
need(re.search(r"#define\s+STLAB_SLEEP_HOLD_MS\s+2000\b", cfg) is not None, "giu nut trang 2000 ms")
cv = body(ecc, "void OwlEyesDisplay::ChangeVolume(")
need("STLAB_MAX_VOLUME" in cv and "STLAB_VOL_STEP" not in cv or "set_volume_(" in cv, "ChangeVolume kep 0..STLAB_MAX_VOLUME")
need("std::clamp" in cv and "STLAB_MAX_VOLUME" in cv and "set_volume_(nv)" in cv and 'SendControl("volume"' in cv, "ChangeVolume: kep, ap tren bo, bao may chu")
need("cur >= STLAB_MAX_VOLUME" in cv and "ShowVolOverlay(cur, true)" in cv, "cham + o tran 50: khong to them, vach nhay + MAX")
need("1500" in ecc and "kVolShowMs" in body(ecc, "void OwlEyesDisplay::ShowVolOverlay("), "vach to hien 1,5 s")
need("MAX" in ecc and "lv_anim" in body(ecc, "void OwlEyesDisplay::ShowVolOverlay(") or "StartAnim(" in body(ecc, "void OwlEyesDisplay::ShowVolOverlay("), "vach cam nhay + chu MAX")
ct = body(ecc, "void OwlEyesDisplay::ControlTick(")
need("STLAB_SLEEP_HOLD_MS" in ct and "touch_now_" in ct and "sleep_cb_" in ct and "CancelHold()" in ct, "giu 2 s moi ngu, nha tay thi huy")
need("lv_arc_set_value(hold_arc_" in ct, "vong chay tien do khi giu")
need("StartHold(" in body(ecc, "bool OwlEyesDisplay::HandleControlTouch("), "cham nut trang chi bat dau giu (khong ngu ngay)")
hs = body(ecc, "bool OwlEyesDisplay::HandleControlTouch(")
need("sleep_cb_" not in hs, "cham nhanh nut trang khong goi ngu")
for z in ("kZoneFull", "kZoneCompact", "kZoneYes", "kZoneNo", "kZoneClose"):
    need(z in ecc, "vung cham " + z)
zs = re.search(r"kZoneFull\[6\]\s*=\s*\{\{([^;]*)\};", ecc)
need(zs is not None, "kZoneFull co 6 vung")
if zs:
    zr = [tuple(int(x) for x in m) for m in re.findall(r"\{(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\}", "{" + zs.group(1))]
    btn = [(6, 8, 56, 56), (6, 176, 56, 56), (258, 8, 56, 56), (258, 70, 56, 56), (258, 132, 56, 40), (258, 186, 56, 46)]
    good = len(zr) == 6
    for z, (bx, by, bw, bh) in zip(zr, btn):
        good = good and z[0] <= bx and z[1] <= by and z[2] >= bx + bw and z[3] >= by + bh and (z[2] - z[0]) >= bw and (z[3] - z[1]) >= bh
    need(good, "6 vung cham phu kin nut mockup (>= kich thuoc nut)")
for n in ("258", "70", "132", "186", "176", "150", "162"):
    need(re.search(r"\b%s\b" % n, ecc) is not None, "toa do mockup %s" % n)
need(all(re.search(r"\b%s\b" % n, ecc) for n in ("kTopicName", "kTopicLabel", "kTopicPic")), "luoi 6 the chu de")
for t in ('"hello"', '"family"', '"colours"', '"animals"', '"food"', '"outside"'):
    need(t in ecc, "chu de " + t)
need('"next"' in ecc and '"prev"' in ecc and '"topic"' in ecc and '"sleep"' in ecc and '"volume"' in ecc, "dung 5 action next/prev/topic/volume/sleep")
need("SetControlNotifier" in board and "notifications/stlab_control" in board and "SendMcpMessage" in board, "board gui notifications/stlab_control")
need("SetVolumeAccess" in board and "SetOutputVolume" in board and "STLAB_MAX_VOLUME" in board, "board noi am luong that (SetOutputVolume, tran)")
need("SetSleepHandler" in board and "SleepTask" in board and "SetWakeHandler" in board and "ToggleChatState" in board, "board noi ngu/bat phien")
need("sleeping_.load()" in body(ecc, "void OwlEyesDisplay::HandleTouch(") and "ov_.load()" in body(ecc, "void OwlEyesDisplay::HandleTouch("), "HandleTouch phan nhanh ngu/hop thoai/the chu")
cs = body(ecc, "bool OwlEyesDisplay::CanShowCard(")
need("ov_.load()" in cs, "the chu khong de len hop thoai")
need("kCtlCompact" in ct and "kCtlAsleep" in ct and "kCtlHidden" in ct, "ControlTick: chi giu nut am luong khi hien the chu, nut Play khi ngu")
need("setTimeout" not in ecc and ecc.count("lv_timer_create") == 1, "khong them timer ve lien tuc (chi 1 tick 50 ms cu)")

# 5. Build moi + gate cu
bin_ = H / "build-src" / "build" / "xiaozhi.bin"
srcs = [B / "owl_eyes_display.cc", B / "owl_eyes_display.h", B / "stlab_s3.cc", B / "config.h"]
need(bin_.exists() and all(bin_.stat().st_mtime > s.stat().st_mtime for s in srcs if s.exists()), "xiaozhi.bin moi hon ma nguon")
blog = read(H / "build.log")
need(bool(blog) and "error:" not in blog, "build.log khong loi")
ga = H / "build-src" / "build" / "generated_assets.bin"
need(ga.exists() and ga.stat().st_size > 1_000_000, "generated_assets.bin > 1 MB (co hinh)")
need(re.search(r"\bTODO\b|\bFIXME\b", board + eyes) is None, "khong TODO/FIXME trong ma bo")
for g in ("check_s3.py", "check_display.py"):
    r = subprocess.run([sys.executable, str(H / g)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    need(r.returncode == 0, g + " PASS" + ("" if r.returncode == 0 else ": " + " | ".join(l for l in r.stdout.splitlines() if l.startswith("FAIL"))[:300]))

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
