"""Mockup man BAI HOC DOC cho Cu Bong (TFT 320 x 240 ngang, ~57,6 x 43,2 mm, ~5,6 px/mm) - 2026-11-29 (v2, Tuan duyet huong).
Tuan: "bai hoc thi doc phai hien thi chu lien tuc, khong nhay man hinh" -> bo cuc CO DINH suot buoi hoc, the + cau dung TOAN be ngang:
  dai tren (y0-44) = mat nho + nut loa goc tren trai | the tu (x10-310) | dai cau mau karaoke (x10-310).
  Cham nut loa -> lop am luong +/- (nut 112 px ~ 20 mm) 3 s roi tu an.
Ra: concepts/lesson-*.png (320x240 dung pixel) + *-x3.png + contact-sheet-lesson.png. Emoji Segoe + Comic Sans chi minh hoa
(ban that: Twemoji CC-BY + Andika OFL).   Chay: python make_screen_lesson.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'concepts')
LBL = os.path.join(HERE, '..', '..', '..', 'studio', 'design', 'fonts', 'BeVietnamPro-Bold.ttf')
EMO, KID = 'C:/Windows/Fonts/seguiemj.ttf', 'C:/Windows/Fonts/comicbd.ttf'
BG, CARD, INK = '#0A0F18', '#FFF3DF', '#22304A'
BLUE, YEL, PINK, GREEN, ORANGE = '#4FC3F7', '#FFC83D', '#FF7FB0', '#5BD27A', '#FF8A3D'
BTN, UNREAD = '#1E2A40', '#A9A394'
# vung (px, K=1): x0, y0, x1, y1
Z_SPK = (6, 4, 46, 40)          # nut loa nho
Z_CARD = (10, 46, 310, 140)     # the tu
Z_BAND = (10, 146, 310, 232)    # dai cau
SENT_MAX, SENT_MIN, SENT_W = 56, 34, 282
WORD_PX, EMO_PX = 48, 34
K = 1


def f(path, px):
    return ImageFont.truetype(path, max(1, int(round(px * K))))


def emoji(d, ch, cx, cy, px):
    fo = f(EMO, px)
    b = d.textbbox((0, 0), ch, font=fo, embedded_color=True)
    d.text((cx * K - (b[0] + b[2]) / 2, cy * K - (b[1] + b[3]) / 2), ch, font=fo, embedded_color=True)


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, **kw)


def mini_eyes(d, cy, col):
    for ex in (160 - 26, 160 + 26):
        x, y, r = ex * K, cy * K, 15 * K
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
        d.ellipse([x - r * .5, y - r * .5 + 2 * K, x + r * .5, y + r * .5 + 2 * K], fill='#14203A')
        d.ellipse([x + 4 * K, y - 9 * K, x + 9 * K, y - 4 * K], fill='white')


def big_eyes(d, cx, cy, r, col):
    for ex in (cx - r * 1.55, cx + r * 1.55):
        x, y, rr = ex * K, cy * K, r * K
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
        d.ellipse([x - rr * .5, y - rr * .5 + 3 * K, x + rr * .5, y + rr * .5 + 3 * K], fill='#14203A')
        d.ellipse([x + rr * .25, y - rr * .6, x + rr * .6, y - rr * .25], fill='white')


def spk_btn(d, active=False):
    x0, y0, x1, y1 = Z_SPK
    rrect(d, x0, y0, x1, y1, 10, fill='#2C3D5E' if active else BTN, outline=YEL if active else None, width=int(2 * K))
    emoji(d, '\U0001F50A', (x0 + x1) / 2, (y0 + y1) / 2, 20)


def word_card(d, ch, word):
    rrect(d, *Z_CARD, 16, fill=CARD)
    emoji(d, ch, 160, 69, EMO_PX)
    fo = f(KID, WORD_PX); tw = d.textlength(word, font=fo); x = 160 * K - tw / 2
    asc, desc = fo.getmetrics(); y = 117 * K - (asc + desc) / 2
    for i, c in enumerate(word):
        d.text((x, y), c, font=fo, fill=ORANGE if i == 0 else INK); x += d.textlength(c, font=fo)


def _w(d, fo, ws):
    return sum(d.textlength(w, font=fo) for w in ws) + d.textlength(' ', font=fo) * max(0, len(ws) - 1)


def layout(words):
    """(size, [dong]) : 1 dong 56 -> 40 px; khong vua thi 2 dong can bang 36 -> 34 px; khong vua nua = None (chi the tu)."""
    if len(words) > 6:
        return None
    d = ImageDraw.Draw(Image.new('RGB', (4, 4)))
    for sz in range(SENT_MAX, 39, -1):
        if _w(d, ImageFont.truetype(KID, sz), words) <= SENT_W:
            return sz, [words]
    for sz in range(36, SENT_MIN - 1, -1):
        fo = ImageFont.truetype(KID, sz)
        best = min(range(1, len(words)), key=lambda i: max(_w(d, fo, words[:i]), _w(d, fo, words[i:])), default=None)
        if best and max(_w(d, fo, words[:best]), _w(d, fo, words[best:])) <= SENT_W:
            return sz, [words[:best], words[best:]]
    return None


def fit_size(words):
    r = layout(words)
    return r and (r[0], len(r[1]))


def sentence(d, words, cur, border=None):
    """cur: tu dang doc; -1 chua bat dau; len(words) = xong. Da doc INK, dang doc ORANGE + gach YEL, chua doc UNREAD."""
    rrect(d, *Z_BAND, 14, fill=CARD, outline=border, width=int(3 * K) if border else 0)
    size, lines = layout(words)
    fo = f(KID, size); sp = d.textlength(' ', font=fo); asc, desc = fo.getmetrics()
    pitch = (asc + desc) * (0.92 if len(lines) > 1 else 1)
    cy = (Z_BAND[1] + Z_BAND[3]) / 2 * K
    idx = 0
    for li, ln in enumerate(lines):
        tot = sum(d.textlength(w, font=fo) for w in ln) + sp * (len(ln) - 1)
        x = 160 * K - tot / 2; y = cy + (li - (len(lines) - 1) / 2) * pitch - (asc + desc) / 2
        for w in ln:
            col = INK if idx < cur else (ORANGE if idx == cur else UNREAD)
            tw = d.textlength(w, font=fo); d.text((x, y), w, font=fo, fill=col)
            if idx == cur:
                d.rounded_rectangle([x, y + asc + 1 * K, x + tw, y + asc + 5 * K], 2 * K, fill=YEL)
            x += tw + sp; idx += 1
    return size


def empty_band(d):
    d.rounded_rectangle([Z_BAND[0] * K, Z_BAND[1] * K, Z_BAND[2] * K, Z_BAND[3] * K], 14 * K, outline='#2A3448', width=int(2 * K))


def volume_layer(im, level=3):
    """Lop am luong: phu the + cau (mo), 2 nut 112 x 112 px (~20 mm), vach 5 muc, thanh dem 3 s."""
    ov = Image.new('RGBA', im.size, (10, 15, 24, 225)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle([10 * K, 48 * K, 310 * K, 232 * K], 16 * K, fill=(30, 42, 64, 250), outline=YEL, width=int(3 * K))
    out = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(out)
    for bx, sign in ((24, '-'), (184, '+')):          # nut: x24-136 va x184-296, y 80-192
        rrect(d, bx, 80, bx + 112, 192, 20, fill='#2C3D5E')
        cx, cy, a, t = (bx + 56) * K, 136 * K, 28 * K, 7 * K
        d.rounded_rectangle([cx - a, cy - t, cx + a, cy + t], t, fill='white')
        if sign == '+':
            d.rounded_rectangle([cx - t, cy - a, cx + t, cy + a], t, fill='white')
    for i in range(5):                               # vach muc giua 2 nut
        h = 14 + 10 * i; x0 = 148 + i * 5
        d.rounded_rectangle([x0 * K, (160 - h / 2 + 10) * K, (x0 + 3) * K, (160 + h / 2 + 10) * K], 1 * K,
                            fill=[GREEN, GREEN, YEL, YEL, ORANGE][i] if i < level else '#2A3448')
    emoji(d, '\U0001F50A', 160, 112, 24)
    d.rounded_rectangle([40 * K, 212 * K, 280 * K, 220 * K], 4 * K, fill='#2A3448')      # thanh dem 3 s
    d.rounded_rectangle([40 * K, 212 * K, 170 * K, 220 * K], 4 * K, fill=YEL)
    return out


def frame(eye_col, spk_active=False):
    im = Image.new('RGB', (320 * K, 240 * K), BG); d = ImageDraw.Draw(im)
    mini_eyes(d, 23, eye_col); spk_btn(d, spk_active)
    return im, d


def screen(name):
    if name == '1-reading':
        im, d = frame(YEL); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 1)
    elif name == '2-wait-child':
        im, d = frame(BLUE); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 3, border=BLUE)
        d.rectangle([0, 0, 320 * K - 1, 240 * K - 1], outline=BLUE, width=int(4 * K))
    elif name == '3-new-word':
        im, d = frame(YEL); word_card(d, '\U0001F34E', 'apple'); sentence(d, ['An', 'apple,', 'please.'], 1)
        rrect(d, 250, 52, 302, 72, 8, fill=GREEN); d.text((276 * K, 62 * K), 'NEW', font=f(LBL, 13), fill='white', anchor='mm')
    elif name == '4-long-sentence':
        im, d = frame(YEL); word_card(d, '\U0001F34E', 'apple'); empty_band(d)
    elif name == '5-viet':
        im, d = frame(YEL); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 3)
    elif name == '6-volume':
        im, d = frame(YEL, True); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 1)
        im = volume_layer(im); d = ImageDraw.Draw(im)
        d.ellipse([(Z_SPK[2] - 6) * K, (Z_SPK[3] - 6) * K, (Z_SPK[2] + 14) * K, (Z_SPK[3] + 14) * K], outline='white', width=int(2 * K))
    return im


NAME = {
    '1-reading': ('1. Cô đang đọc', '"I like milk." – từ like sáng (cam + gạch vàng)'),
    '2-wait-child': ('2. Chờ bé nói', 'cả câu đậm; viền + mắt xanh = đang nghe'),
    '3-new-word': ('3. Từ mới', 'apple: hình + chữ ngay chỗ cũ, huy hiệu NEW'),
    '4-long-sentence': ('4. Câu quá dài', 'chỉ thẻ từ + hình; dải dưới trống, bố cục giữ'),
    '5-viet': ('5. Cô nói tiếng Việt', 'giữ nguyên thẻ + câu cũ, không đổi gì'),
    '6-volume': ('6. Chạm nút loa', 'lớp âm lượng, nút 112 px (~20 mm), tự ẩn sau 3 s'),
}


def compare_tile(tw, th):
    t = Image.new('RGB', (tw, th), '#F4EFE6'); d = ImageDraw.Draw(t)
    sw, sh = 160, 118
    o1 = Image.new('RGB', (320, 240), BG); od = ImageDraw.Draw(o1)
    mini_eyes(od, 23, YEL); word_card(od, '\U0001F95B', 'milk'); empty_band(od)
    o2 = Image.new('RGB', (320, 240), BG); big_eyes(ImageDraw.Draw(o2), 160, 112, 34, YEL)
    t.paste(o1.resize((sw, sh), Image.LANCZOS), (6, 24)); t.paste(o2.resize((sw, sh), Image.LANCZOS), (214, 24))
    d.polygon([(180, 74), (194, 74), (194, 66), (208, 82), (194, 98), (194, 90), (180, 90)], fill='#B3261E')
    t.paste(screen('1-reading').resize((sw, sh), Image.LANCZOS), (6, 164))
    fl = ImageFont.truetype(LBL, 12)
    d.text((6, 6), 'HIỆN TẠI: thẻ 8 s, rồi nhảy về mắt to (chớp)', font=fl, fill='#B3261E')
    d.text((6, 146), 'MỚI: bố cục cố định cả buổi, chỉ chữ đổi màu', font=fl, fill='#1E7A3C')
    d.text((176, 200), 'Không nháy, không mất\nchữ khi bé còn nhìn.', font=fl, fill='#22304A')
    return t


if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    tiles = []
    for n in NAME:
        K = 1; screen(n).save(os.path.join(C, f'lesson-{n}.png'))
        K = 3; im3 = screen(n); im3.save(os.path.join(C, f'lesson-{n}-x3.png')); tiles.append((n, im3))
    K = 1
    TW, TH, PAD, LH = 384, 288, 14, 54
    sheet = Image.new('RGB', (3 * TW + 4 * PAD, 3 * (TH + LH) + 4 * PAD + 44), '#F4EFE6'); d = ImageDraw.Draw(sheet)
    d.text((PAD, 12), 'Cú Bông – màn BÀI HỌC ĐỌC v2: thẻ + câu toàn bề ngang, nút loa góc trên trái (mockup 320×240)', font=ImageFont.truetype(LBL, 21), fill='#22304A')
    for i, (n, im) in enumerate(tiles + [('cmp', None)]):
        x = PAD + (i % 3) * (TW + PAD); y = 44 + PAD + (i // 3) * (TH + LH + PAD)
        if im is not None:
            sheet.paste(im.resize((TW, TH), Image.LANCZOS), (x, y)); t, s = NAME[n]
        else:
            sheet.paste(compare_tile(TW, TH), (x, y)); t, s = 'So sánh hiện tại / mới', 'trên: hiện tại – dưới: mới'
        d.text((x, y + TH + 6), t, font=ImageFont.truetype(LBL, 18), fill='#22304A')
        d.text((x, y + TH + 30), s, font=ImageFont.truetype(LBL, 12), fill='#5A6273')
    sheet.save(os.path.join(HERE, 'contact-sheet-lesson.png'))
    for s in ['milk.', 'I like milk.', 'An apple, please.', 'I see a cat.', 'I see a big cat.', 'I like red apples now.', 'I have a big red cat.', 'We like to eat red apples.']:
        print(len(s.split()), 'tu', repr(s), '->', fit_size(s.split()))
    print('ok', sheet.size)
