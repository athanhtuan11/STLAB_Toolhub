"""Man tuong tac chu viet Cu Bong: ham thuan cho cau noi (khong I/O). Spec: firmware/xiaozhi-s3/spec-literacy.md muc 0 + 2."""
import re
import time

RECENT_S = 10.0
WORD_RE = re.compile(r"^[a-z][a-z \-']{0,30}$")
SCREENS = ("word", "pick", "letter", "sticker")


def clean_word(w):
    """Chuan hoa 1 tu gui xuong bo: chu thuong a-z, cach, '-', '''; sai dang -> None."""
    if not isinstance(w, str):
        return None
    w = " ".join(w.lower().split())
    return w if WORD_RE.match(w) else None


def find_lesson_word(text, words, recent, now=None):
    """Tu cua buoi xuat hien SOM NHAT trong text (khop nguyen tu, khong phan biet hoa thuong, cum 2 tu OK),
    bo tu da hien trong RECENT_S giay (recent: word -> epoch). Khong co -> None."""
    if not text or not words:
        return None
    now = time.time() if now is None else now
    low = " ".join(text.lower().split())
    best, best_pos = None, None
    for w in words:
        w = clean_word(w)
        if not w:
            continue
        t = (recent or {}).get(w)
        if t is not None and now - t < RECENT_S:
            continue
        m = re.search(r"(?<![a-z'\-])" + re.escape(w) + r"(?![a-z'\-])", low)
        if m and (best_pos is None or m.start() < best_pos or (m.start() == best_pos and len(w) > len(best))):
            best, best_pos = w, m.start()
    return best


def touch_to_prompt(params, word_list, older):
    """Cau chen cho Gemini khi be cham man; None neu tham so la/khong thuoc tu cua buoi."""
    if not isinstance(params, dict):
        return None
    scr = params.get("screen")
    if scr not in SCREENS:
        return None
    word = clean_word(params.get("word"))
    allowed = {clean_word(w) for w in (word_list or [])}
    if not word or word not in allowed:
        return None
    if scr == "word":
        return f"[touch] The child tapped the card '{word}'. Say '{word}' again slowly, once."
    if scr == "pick":
        if params.get("correct") is True:
            return f"[touch] The child chose '{word}' - correct! Praise in one short sentence."
        return (f"[touch] The child chose '{word}' - not this one. Give a kind hint in one short sentence "
                "and let the child try the other card.")
    if scr == "letter":
        return (f"[touch] The child tapped the first letter '{word[0]}' of '{word}'. "
                f"Say the letter sound of '{word[0]}', then say '{word}' once.")
    return f"[touch] The child tapped the sticker '{word}'. Say '{word}' once, cheerfully."


# ---------------------------------------------------------------------------------------------------------------------
# 2.5.2.15 man BAI HOC DOC: tach cau tieng Anh trong loi co + lich to sang tung tu (karaoke). Ham thuan, khong I/O.
# Spec: firmware/xiaozhi-s3/spec-lesson-screen.md muc 2 (M1-M3).
# ---------------------------------------------------------------------------------------------------------------------
SENTENCE_MAX_WORDS = 6
_DELIMS = ".!?:;,\n"
_KEEP_PUNCT = ".!?,"              # dau cuoi menh de duoc giu lai de hien tren man
_VI_CHARS = re.compile(
    "[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)
# Tu Viet khong dau hay gap. KHONG dua tu trung tieng Anh (a, me, hay, do, to, an, on, day, ten, cam, doc...)
VI_PLAIN = frozenset("""con co nha nhe oi ba minh ban nao gioi qua roi noi theo lai nhi va cua nay kia het rat khong duoc
cho thu nhat tieng anh bai xem nhin chao tam biet""".split())
_TOKEN_OK = re.compile(r"^[A-Za-z][A-Za-z'\-]*$")


def _norm_text(text):
    return (text or "").replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')


def english_clauses(text):
    """Tach loi co theo `. ! ? : ; ,` va xuong dong. Tra list (text, start, end): menh de TIENG ANH 1-6 tu
    (khong ky tu co dau Viet, khong co tu Viet khong dau thuong gap, moi tu chi a-z ' -). text gom dau cuoi , . ! ? neu co;
    text == goc[start:end] (goc = text da chuan hoa dau nhay cong - cung do dai)."""
    t = _norm_text(text)
    out = []
    pos = 0
    n = len(t)
    while pos < n:
        j = pos
        while j < n and t[j] not in _DELIMS:
            j += 1
        end = j
        if j < n and t[j] in _KEEP_PUNCT:
            end = j + 1
        raw = t[pos:end]
        seg = raw.strip()
        if seg:
            s0 = pos + (len(raw) - len(raw.lstrip()))
            e0 = s0 + len(seg)
            body = seg.rstrip(_KEEP_PUNCT).strip()
            toks = [x.strip("\"*()[]") for x in body.split()]
            if (1 <= len(toks) <= SENTENCE_MAX_WORDS and not _VI_CHARS.search(seg)
                    and all(_TOKEN_OK.match(x) for x in toks) and not any(x.lower() in VI_PLAIN for x in toks)):
                out.append((seg, s0, e0))
        pos = max(j + 1, end)
    return out


def pick_sentence(text, lesson_words, complete_only=False):
    """Menh de tieng Anh DAU TIEN chua tu cua buoi. Tra (text, start, end, word) hoac None.
    complete_only: bo menh de cuoi chua co dau ngat (con co the dai them)."""
    full = _norm_text(text)
    for seg, s0, e0 in english_clauses(full):
        if complete_only and not (e0 < len(full) or seg[-1] in _KEEP_PUNCT):
            continue
        low = " ".join(seg.lower().split())
        for w in lesson_words or []:
            w = clean_word(w)
            if w and re.search(r"(?<![a-z'\-])" + re.escape(w) + r"(?![a-z'\-])", low):
                return (seg, s0, e0, w)
    return None


class KaraokeSync:
    """Dong bo cau voi tieng noi (UOC TINH, khong phai do thoi gian that). Moi doan output_transcription toi, ghi vi tri am thanh
    (so mau PCM dau ra cua Gemini da nhan cho luot nay) -> moc (so ky tu, so mau). Vi tri 1 ky tu = noi suy tuyen tinh giua 2 moc."""

    def __init__(self, out_rate=24000):
        self.out_rate = out_rate
        self.samples = 0
        self.t0 = None                 # luc nhan am thanh/chu dau tien cua luot (xap xi luc bat dau phat)
        self.marks = [(0, 0)]
        self.handles = []              # hen gio dang cho (asyncio TimerHandle)
        self.shown = False             # da gui show_sentence trong luot nay
        self.done_end = 0              # ky tu cuoi cua cau da xu ly (quet tiep tu day)
        self.floor_t = 0.0             # luot nay khong the bat dau phat som hon moc nay (luot truoc con dang phat)

    def note_audio(self, nbytes, now=None):
        if self.t0 is None:
            self.t0 = time.time() if now is None else now
        self.samples += nbytes // 2

    def note_text(self, total_len, now=None):
        if self.t0 is None:
            self.t0 = time.time() if now is None else now
        last_c, last_s = self.marks[-1]
        if total_len < last_c:                 # reply_txt vua bi dat lai: bat dau lai thang do
            self.marks = [(0, self.samples)]
            self.done_end = 0
        elif total_len == last_c and self.samples == last_s:
            return
        if total_len > self.marks[-1][0] or self.samples != self.marks[-1][1]:
            self.marks.append((total_len, self.samples))

    def samples_at(self, ch):
        m = self.marks
        if ch <= m[0][0]:
            return m[0][1]
        for (c0, s0), (c1, s1) in zip(m, m[1:]):
            if ch <= c1:
                if c1 == c0:
                    return s1
                return s0 + (s1 - s0) * (ch - c0) / (c1 - c0)
        return m[-1][1]

    def play_time(self, ch, delay_s, lead_s):
        t0 = max(time.time() if self.t0 is None else self.t0, self.floor_t)
        return t0 + self.samples_at(ch) / self.out_rate + delay_s - lead_s

    def plan(self, seg, seg_start, delay_s, lead_s):
        """-> (tu, [gio bat dau to sang tung tu, tang dan], gio het cau). tu = list tu hien tren man."""
        words, times = [], []
        for m in re.finditer(r"\S+", seg):
            words.append(m.group(0).strip("\"*()[]"))
            t = self.play_time(seg_start + m.start(), delay_s, lead_s)
            times.append(max(t, times[-1]) if times else t)
        end_t = max(self.play_time(seg_start + len(seg), delay_s, lead_s), times[-1] if times else 0.0)
        return words, times, end_t
