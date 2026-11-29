# Gate 2.5.2.15 phan MAY CHU: man BAI HOC DOC cau karaoke (spec-lesson-screen.md M1-M3). Bat ma gia, khong can mang/Gemini.
# Chay: runtime\.venv\Scripts\python.exe -X utf8 test_lesson_sentence.py
# Cau mau: cac reply trong spec/gate (lay tu log buoi hoc that) + cau Viet/Anh tron tu nghi them theo cach co hay noi.
import asyncio, os, sys, tempfile, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "live"))
os.environ["STLAB_LEARNERS_PATH"] = str(Path(tempfile.mkdtemp(prefix="stlab-ls-")) / "learners.json")
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

import screen   # noqa: E402
import bridge   # noqa: E402

W = ["milk", "apple", "cat", "red", "ice cream"]
# (loi co, menh de mong doi (khong dau cuoi) hoac None)
CASES = [
    ("Con nói theo cô: milk!", "milk"),
    ("I like milk. Con nói lại nhé!", "I like milk"),
    ("Giỏi quá! Bây giờ, con nói lại từ này nhé: milk!", "milk"),
    ("An apple, please.", "An apple"),
    ("Con mèo là cat. Cat!", "Cat"),
    ("Cô mời bạn Kay phát âm từ này nhé.", None),
    ("Con noi theo co nha", None),                                           # Viet khong dau
    ("This is a red apple and it is very very big today.", None),            # > 6 tu
    ("Hello! Con nói theo cô nhé: I see a red cat.", "I see a red cat"),     # Anh + Viet tron, cau Anh 5 tu
    ("Wow, con giỏi quá! Apple! Apple!", "Apple"),                           # 'Wow' khong chua tu cua buoi
    ("Bây giờ mình học từ mới: ice cream. Ice cream!", "ice cream"),         # cum 2 tu
    ("I like red apples now, con nói lại nhé.", None),                       # 'apples' khac 'apple', 'red' o menh de khac -> xem duoi
    ("Con nhìn nhé. The cat is big.", "The cat is big"),
    ("Tuyệt vời!\nWe like milk.\nNói theo cô nha.", "We like milk"),         # xuong dong
    ("Bé nói lại nha: red, red, red!", "red"),
    ("Don't touch the red cat!", "Don't touch the red cat"),                 # dau nhay don
]
for text, want in CASES:
    got = screen.pick_sentence(text, W)
    g = got[0].strip(" .!?,") if got else None
    if text.startswith("I like red apples now"):
        # 'I like red apples now' bi tach boi dau phay -> menh de 1 co 'red' (5 tu) hop le
        ok(got is not None and "red" in got[0].lower(), "M1 pick_sentence(%r) -> %r (menh de dau chua 'red')" % (text, g))
        continue
    ok(g == want if want is None else (g is not None and g.lower() == want.lower()), "M1 pick_sentence(%r) -> %r (muon %r)" % (text, g, want))
ok(len(CASES) >= 12, "M1 >= 12 cau mau (%d)" % len(CASES))

# english_clauses: span khop goc, 1-6 tu, khong Viet
for text, _ in CASES:
    for seg, s0, e0 in screen.english_clauses(text):
        t = screen._norm_text(text)
        if t[s0:e0] != seg or not (1 <= len(seg.split()) <= 6):
            ok(False, "M1 english_clauses span sai: %r" % text); break
else:
    ok(True, "M1 english_clauses: moi menh de text == goc[start:end], 1-6 tu")
vi = [c for t, _ in CASES for c in screen.english_clauses(t) if screen._VI_CHARS.search(c[0])]
ok(not vi, "M1 khong menh de nao co ky tu co dau Viet")
ok(screen.english_clauses("Con nói theo cô: milk!") == [("milk!", 17, 22)], "M1 english_clauses toa do dung")
ok(screen.pick_sentence("I like milk", W, complete_only=True) is None and screen.pick_sentence("I like milk", W) is not None,
   "M1 complete_only bo menh de cuoi chua co dau ngat")

# KaraokeSync: noi suy tuyen tinh, tang dan
k = screen.KaraokeSync(24000)
k.t0 = 1000.0
k.marks = [(0, 0), (10, 12000), (20, 36000)]
ok(abs(k.samples_at(5) - 6000) < 1e-6 and abs(k.samples_at(15) - 24000) < 1e-6 and k.samples_at(99) == 36000, "M2 noi suy so mau theo ky tu")
words, times, end_t = k.plan("I like milk.", 0, 0.3, 0.3)
ok(words == ["I", "like", "milk."] and times == sorted(times) and end_t >= times[-1], "M2 plan: tu dung, gio tang dan, het cau >= tu cuoi: %s" % [round(t - 1000, 3) for t in times])
k2 = screen.KaraokeSync(24000); k2.t0 = 1000.0; k2.floor_t = 1002.0
ok(k2.play_time(0, 0.0, 0.0) == 1002.0, "M2 floor_t: luot moi khong phat som hon luot cu")

def mk():
    s = object.__new__(bridge.Session)
    s.screen_ok = True
    s.lesson_words, s.lesson_new, s.stickers_done = list(W), ["milk"], False
    s.screen_tasks = set(); s.screen_shown = {}; s.screen_at = 0
    s.reply_txt = ""
    s.pcm_buf = b""; s.tts_lv = []; s.out_q = asyncio.Queue()
    s.calls = []
    async def fake_mcp(method, params=None):
        s.calls.append((time.time(), params["name"], params["arguments"]))
        return {"result": True}
    s.mcp_call = fake_mcp
    return s

def names(s):
    return [(c[1].split(".")[-1], c[2].get("index", c[2].get("text"))) for c in s.calls]

async def main():
    ok(bridge.SENTENCE_LEAD_MS == 300 and bridge.SENTENCE_PLAY_DELAY_MS == bridge.PRE_BUFFER * 60, "M2 hang SENTENCE_LEAD_MS=300, SENTENCE_PLAY_DELAY_MS=PRE_BUFFER*60")
    # M2: cau Anh -> show_sentence ngay, sentence_mark(0,1,2) tang dan, roi -1
    s = mk()
    s._ks().note_audio(int(24000 * 2 * 0.05))
    s.reply_txt += "I like "; s.sentence_scan()
    ok(not s.calls, "M2 chua co dau ngat -> chua hien cau")
    s._ks().note_audio(int(24000 * 2 * 0.60))
    s.reply_txt += "milk. Con nói lại nhé!"; s.sentence_scan()
    await asyncio.sleep(0.02)
    ok(names(s) and names(s)[0] == ("show_sentence", "I like milk."), "M2 show_sentence ngay voi cau: %s" % names(s)[:1])
    ok(s.calls[0][2]["word"] == "milk", "M2 show_sentence kem tu dich 'milk'")
    await asyncio.sleep(1.0)
    seq = [n for n in names(s) if n[0] == "sentence_mark"]
    idx = [i for _, i in seq]
    ok(idx == [0, 1, 2, -1], "M2 sentence_mark(0,1,2) roi -1 theo thu tu: %s" % idx)
    ts = [c[0] for c in s.calls if c[1].endswith("sentence_mark")]
    ok(ts == sorted(ts), "M2 gio gui mark tang dan")
    # M3: tiep Viet -> khong gui them gi
    n0 = len(s.calls)
    s.reply_txt += " Giỏi quá, con nói theo cô nhé."; s.sentence_scan()
    await asyncio.sleep(0.05)
    ok(len(s.calls) == n0, "M3 co noi tieng Viet -> khong gui gi")
    # M3: cau > 6 tu -> khong show_sentence, show_word nhu cu
    s = mk()
    s._ks().note_audio(48000)
    s.reply_txt = "This is a red apple and it is very big today. "; s.sentence_scan(); s.screen_scan_reply()
    await asyncio.sleep(0.05)
    nm = names(s)
    ok(all(n[0] != "show_sentence" for n in nm) and ("show_word", "red") in [(a, (s.calls[i][2].get("word"))) for i, (a, _) in enumerate(nm)], "M3 cau > 6 tu: chi show_word: %s" % nm)
    # M2: ngat giua chung -> huy hen con lai + mark(-1) dung 1 lan, khong mark nao nua
    s = mk()
    s._ks().note_audio(int(24000 * 2 * 3.0))   # 3 s am thanh -> mark(1) o ~1 s, mark(2) o ~2 s
    s.reply_txt += "I like milk."; s.sentence_scan()
    await asyncio.sleep(0.25)
    s.clear_out()      # be noi chen / BargeGate
    await asyncio.sleep(0.3)
    snap = names(s)
    await asyncio.sleep(1.5)
    seq = [i for n, i in names(s) if n == "sentence_mark"]
    ok(names(s) == snap, "M2 sau khi ngat khong con mark nao den muon")
    ok(seq.count(-1) == 1 and seq[-1] == -1 and all(i < 2 for i in seq), "M2 ngat: chi mark som + dung 1 mark(-1): %s" % seq)
    ok(s.ks.handles == [] and not s.ks.shown, "M2 ngat: trang thai karaoke dat lai")
    # M2: STOP cua pacer huy hen cua luot da seal
    s = mk()
    s._ks().note_audio(int(24000 * 2 * 3.0))
    s.reply_txt += "I like milk."; s.sentence_scan()
    s.ks_seal(); await asyncio.sleep(0.05)
    nprev = len(s.ks_prev)
    s.ks_stop(); await asyncio.sleep(0.3)
    seq = [i for n, i in names(s) if n == "sentence_mark"]
    ok(nprev == 1 and not s.ks_prev and seq[-1] == -1, "M2 STOP: huy hen luot da seal + mark(-1): %s" % seq)
    # M2: cau thu 2 trong luot -> show_sentence hen den luc cau truoc doc xong (khong nhay truoc tieng)
    s = mk()
    s._ks().note_audio(int(24000 * 2 * 2.0))
    s.reply_txt += "I like milk. Milk is white."; s.sentence_scan(); s.sentence_scan()
    await asyncio.sleep(0.05)
    shows = [c for c in s.calls if c[1].endswith("show_sentence")]
    ok(len(shows) == 1, "M2 cau thu 2 chua hien ngay (hen sau): %d show luc dau" % len(shows))
    s.ks_cancel_all(False)
    # M4: man tat -> im lang
    s = mk(); s.screen_ok = False
    s._ks().note_audio(48000); s.reply_txt = "I like milk."; s.sentence_scan(); s.clear_out()
    await asyncio.sleep(0.05)
    ok(not s.calls, "M4 screen_ok False -> khong goi gi")

asyncio.run(main())
print("\nKET QUA:", "PASS" if not fails else "FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
