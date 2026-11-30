# Gate man BAI HOC DOC + cau karaoke (Claude viet 2026-11-29, executor KHONG sua). Spec: spec-lesson-screen.md
# Chay: python check_lesson.py   (sau sync.ps1 + build.ps1)
import re, sys, importlib.util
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

cfg = read(B / "config.h")
cc = read(B / "owl_eyes_display.cc")
hh = read(B / "owl_eyes_display.h")
board = read(B / "stlab_s3.cc")
br = read(S / "bridge.py")
scr = read(S / "screen.py")

# 0. Giao thuc
need('"self.screen.show_sentence"' in board, "tool self.screen.show_sentence")
need('"self.screen.sentence_mark"' in board, "tool self.screen.sentence_mark")
need("ShowSentence" in hh and "SentenceMark" in hh, "OwlEyesDisplay::ShowSentence + SentenceMark")
m = re.search(r"void OwlEyesDisplay::ShowSentence\(.*?\n}\n", cc, re.S)
need(m is not None and re.search(r"[>]\s*6|kMaxSentenceWords", m.group(0) if m else "") is not None, "ShowSentence bo cau > 6 tu")
need(m is not None and "DisplayLockGuard" in (m.group(0) if m else ""), "ShowSentence giu khoa LVGL")
mk = re.search(r"void OwlEyesDisplay::SentenceMark\(.*?\n}\n", cc, re.S)
mkb = mk.group(0) if mk else ""
need(mk is not None and "lv_obj_set_style_text_color" in mkb, "SentenceMark chi doi mau chu")
need(mk is not None and "lv_obj_clean" not in mkb and "lv_obj_delete" not in mkb and "lv_label_create" not in mkb,
     "SentenceMark khong ve lai bo cuc")
# L1 nut loa + lop am luong 3 s
need(re.search(r"kVolPopMs\s*=\s*3000", cc) is not None, "L1 lop am luong tu an sau 3 s (kVolPopMs = 3000)")
need(re.search(r"spk_btn_|speaker_btn_|vol_pop_btn_", cc + hh) is not None, "L1 co nut loa nho")
# L2 phong
fonts = [p.name for p in B.glob("andika_bold_*.c")]
need(len(fonts) >= 3, "L2 phong Andika (%s)" % fonts)
# L5 cham tu trong cau
need("sentence" in cc.lower() and "stlab_touch" in board, "L5 cham tu trong cau -> stlab_touch")
_v = tuple(int(x) for x in read(H / "VERSION").strip().split(".")) if (H / "VERSION").exists() else ()
need(_v >= (2, 5, 2, 15), "L6 VERSION >= 2.5.2.15")
bt = read(Path(r"C:\xzb\s3\build\config\sdkconfig.h"))
need("CONFIG_XPT2046_INTERRUPT_MODE 1" in bt, "ban build that van giu INTERRUPT_MODE")

# M1 tach cau Viet/Anh - chay ham that
spec = importlib.util.spec_from_file_location("screen_mod", S / "screen.py")
ok_import = False
try:
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); ok_import = True
except Exception as e:
    print("loi import screen.py:", e)
need(ok_import and hasattr(mod, "english_clauses") and hasattr(mod, "pick_sentence"), "M1 english_clauses + pick_sentence")
if ok_import and hasattr(mod, "pick_sentence"):
    W = ["milk", "apple", "cat", "red"]
    cases = [
        ("Con nói theo cô: milk!", "milk"),
        ("I like milk. Con nói lại nhé!", "I like milk"),
        ("Giỏi quá! Bây giờ, con nói lại từ này nhé: milk!", "milk"),
        ("An apple, please.", None),          # 'An apple' / 'please' tach theo dau phay: chap nhan menh de chua apple
        ("Con mèo là cat. Cat!", "cat"),
        ("Cô mời bạn Kay phát âm từ này nhé.", None),
        ("Con noi theo co nha", None),        # Viet khong dau -> khong phai tieng Anh
        ("This is a red apple and it is very very big today.", None),  # > 6 tu
    ]
    for text, want in cases:
        try:
            got = mod.pick_sentence(text, W)
            got_t = got[0] if isinstance(got, (tuple, list)) else got
        except Exception as e:
            got_t = "LOI %s" % e
        if text.startswith("An apple"):
            ok = isinstance(got_t, str) and "apple" in got_t.lower()
        elif want is None:
            ok = got_t is None
        else:
            ok = isinstance(got_t, str) and got_t.strip(" .!?,").lower() == want.lower()
        need(ok, "M1 pick_sentence(%r) -> %r (muon %r)" % (text, got_t, want))
# M2 dong bo
need("SENTENCE_LEAD_MS" in br and re.search(r"SENTENCE_LEAD_MS\s*=\s*300\b", br) is not None, "M2 SENTENCE_LEAD_MS = 300")
need("SENTENCE_PLAY_DELAY_MS" in br, "M2 SENTENCE_PLAY_DELAY_MS")
need("self.screen.sentence_mark" in br and "self.screen.show_sentence" in br, "M2 bridge goi show_sentence + sentence_mark")
need(re.search(r"sentence_mark.{0,80}-1", br, re.S) is not None, "M2 gui sentence_mark(-1) khi het luot/ngat")
need("cancel" in br[br.find("sentence"):] if "sentence" in br else False, "M2 huy hen khi ngat")

print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
