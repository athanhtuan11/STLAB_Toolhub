"""Mockup man BAI HOC DOC cho Cu Bong (TFT 320 x 240 ngang, ~57,6 x 43,2 mm, ~5,6 px/mm) - 2026-11-29.
Tuan: "bai hoc thi doc phai hien thi chu lien tuc, khong nhay man hinh" -> bo cuc CO DINH suot buoi hoc:
  dai tren = mat nho | giua = the tu (hinh + chu) | dai duoi = CAU MAU karaoke | cot trai = am luong +/-.
Ra: concepts/lesson-*.png (320x240 dung pixel) + concepts/lesson-*-x3.png (phong to 3 lan) + contact-sheet-lesson.png.
Emoji Segoe + Comic Sans chi minh hoa (ban that: Twemoji CC-BY + Andika OFL; may khong co Andika).
Chay: python make_screen_lesson.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'concepts')
LBL = os.path.join(HERE, '..', '..', '..', 'studio', 'design', 'fonts', 'BeVietnamPro-Bold.ttf')
EMO, KID = 'C:/Windows/Fonts/seguiemj.ttf', 'C:/Windows/Fonts/comicbd.ttf'
BG, CARD, INK = '#0A0F18', '#FFF3DF', '#22304A'
BLUE, YEL, PINK, GREEN, ORANGE = '#4FC3F7', '#FFC83D', '#FF7FB0', '#5BD27A', '#FF8A3D'
BTN, TODO_GRAY = '#1E2A40', '#A9A394'
PXMM = 5.6
K = 1


def f(path, px):
    return ImageFont.truetype(path, max(1, int(round(px * K))))


def emoji(d, ch, cx, cy, px):
    fo = f(EMO, px)
    b = d.textbbox((0, 0), ch, font=fo, embedded_color=True)
    d.text((cx * K - (b[0] + b[2]) / 2, cy * K - (b[1] + b[3]) / 2), ch, font=fo, embedded_color=True)


def mini_eyes(d, cy, col, look='open'):
    for ex in (160 - 26, 160 + 26):
        x, y, r = ex * K, cy * K, 15 * K
        if look == 'happy':
            d.arc([x - r, y - r * .4, x + r, y + r * 1.4], 205, 335, fill=col, width=int(5 * K))
        else:
            d.ellipse([x - r, y - r, x + r, y + r], fill=col)
            d.ellipse([x - r * .5, y - r * .5 + 2 * K, x + r * .5, y + r * .5 + 2 * K], fill='#14203A')
            d.ellipse([x + 4 * K, y - 9 * K, x + 9 * K, y - 4 * K], fill='white')


def big_eyes(d, cx, cy, r, col):
    for ex in (cx - r * 1.55, cx + r * 1.55):
        x, y, rr = ex * K, cy * K, r * K
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col)
        d.ellipse([x - rr * .5, y - rr * .5 + 3 * K, x + rr * .5, y + rr * .5 + 3 * K], fill='#14203A')
        d.ellipse([x + rr * .25, y - rr * .6, x + rr * .6, y - rr * .25], fill='white')


def rrect(d, x0, y0, x1, y1, r, **kw):
    d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, **kw)


def vol_btn(d, y, sign):
    x, w, h = 6, 52, 52
    rrect(d, x, y, x + w, y + h, 12, fill=BTN)
    emoji(d, '\U0001F508', x + 17, y + h / 2, 20)
    cx, cy, a, t = (x + 38) * K, (y + h / 2) * K, 8 * K, 2.6 * K
    d.rounded_rectangle([cx - a, cy - t, cx + a, cy + t], t, fill='white')
    if sign == '+':
        d.rounded_rectangle([cx - t, cy - a, cx + t, cy + a], t, fill='white')


def word_card(d, ch, word, fill=CARD):
    """The tu: x 66..314, y 46..166. Hinh 44 px tren, chu 54 px duoi; chu cai dau cam."""
    rrect(d, 66, 46, 314, 166, 16, fill=fill)
    emoji(d, ch, 190, 78, 40)
    fo = f(KID, 54)
    tw = d.textlength(word, font=fo)
    x = 190 * K - tw / 2
    asc, desc = fo.getmetrics()
    y = 134 * K - (asc + desc) / 2
    for i, c in enumerate(word):
        d.text((x, y), c, font=fo, fill=ORANGE if i == 0 else INK)
        x += d.textlength(c, font=fo)


def sentence(d, words, cur, border=None):
    """Dai duoi y 172..232 x 66..314. cur: chi so tu dang doc; -1 = chua bat dau; len(words) = doc xong.
    Tu da doc = INK dam; dang doc = cam + gach chan vang; chua doc = xam nhat. Chu dung yen, khong doi nen."""
    rrect(d, 66, 172, 314, 232, 14, fill=CARD, outline=border, width=int(3 * K) if border else 0)
    size = 34
    while True:
        fo = f(KID, size)
        sp = d.textlength(' ', font=fo)
        tot = sum(d.textlength(w, font=fo) for w in words) + sp * (len(words) - 1)
        if tot <= 224 * K or size <= 24:
            break
        size -= 1
    x = 190 * K - tot / 2
    asc, desc = fo.getmetrics()
    y = 202 * K - (asc + desc) / 2
    for i, w in enumerate(words):
        col = INK if i < cur else (ORANGE if i == cur else TODO_GRAY)
        tw = d.textlength(w, font=fo)
        d.text((x, y), w, font=fo, fill=col)
        if i == cur:
            d.rounded_rectangle([x, y + asc + 3 * K, x + tw, y + asc + 7 * K], 2 * K, fill=YEL)
        x += tw + sp
    return size


def frame(eye_col, look='open', border=None):
    im = Image.new('RGB', (320 * K, 240 * K), BG); d = ImageDraw.Draw(im)
    mini_eyes(d, 23, eye_col, look)
    vol_btn(d, 56, '+'); vol_btn(d, 114, '-')
    return im, d


def screen(name):
    if name == '1-reading':
        im, d = frame(YEL); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 1)
    elif name == '2-wait-child':
        im, d = frame(BLUE); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 3, border=BLUE)
        d.rectangle([0, 0, 320 * K - 1, 240 * K - 1], outline=BLUE, width=int(4 * K))
    elif name == '3-new-word':
        im, d = frame(YEL); word_card(d, '\U0001F34E', 'apple'); sentence(d, ['An', 'apple,', 'please.'], 1)
        rrect(d, 270, 52, 308, 72, 8, fill=GREEN)
        d.text((289 * K, 62 * K), 'NEW', font=f(LBL, 12), fill='white', anchor='mm')
    elif name == '4-long-sentence':
        im, d = frame(YEL); word_card(d, '\U0001F34E', 'apple')       # cau > 6 tu: dai duoi de trong, bo cuc khong doi
        d.rounded_rectangle([66 * K, 172 * K, 314 * K, 232 * K], 14 * K, outline='#2A3448', width=int(2 * K))
    elif name == '5-viet':
        im, d = frame(YEL); word_card(d, '\U0001F95B', 'milk'); sentence(d, ['I', 'like', 'milk.'], 3)
    return im


NAME = {
    '1-reading': ('1. Cô đang đọc', '"I like milk." – từ like đang sáng (cam + gạch vàng)'),
    '2-wait-child': ('2. Chờ bé nói', 'đọc xong, cả câu đậm; viền + mắt xanh = đang nghe'),
    '3-new-word': ('3. Từ mới', 'apple: hình + chữ ngay chỗ cũ, huy hiệu NEW'),
    '4-long-sentence': ('4. Câu dài > 6 từ', 'chỉ thẻ từ + hình; dải dưới trống, bố cục giữ'),
    '5-viet': ('5. Cô nói tiếng Việt', 'giữ nguyên thẻ + câu cũ, không đổi gì'),
}


def compare_tile(tw, th):
    """Hien tai (the 8 s -> mat to) vs Moi (bo cuc co dinh)."""
    global K
    K = 1
    t = Image.new('RGB', (tw, th), '#F4EFE6'); d = ImageDraw.Draw(t)
    sw, sh = 160, 118
    old1 = Image.new('RGB', (320, 240), BG); od = ImageDraw.Draw(old1)
    mini_eyes(od, 23, YEL); word_card(od, '🥛', 'milk'); od.rounded_rectangle([66, 172, 314, 232], 14, outline='#2A3448', width=2)
    old2 = Image.new('RGB', (320, 240), BG); od = ImageDraw.Draw(old2); big_eyes(od, 160, 112, 34, YEL)
    new = screen('1-reading')
    t.paste(old1.resize((sw, sh), Image.LANCZOS), (6, 24)); t.paste(old2.resize((sw, sh), Image.LANCZOS), (214, 24))
    d.polygon([(180, 74), (194, 74), (194, 66), (208, 82), (194, 98), (194, 90), (180, 90)], fill='#B3261E')
    t.paste(new.resize((sw, sh), Image.LANCZOS), (6, 164))
    fl = ImageFont.truetype(LBL, 12)
    d.text((6, 6), 'HIỆN TẠI: thẻ 8 s, rồi nhảy về mắt to (chớp)', font=fl, fill='#B3261E')
    d.text((6, 146), 'MỚI: bố cục cố định cả buổi, chỉ chữ đổi màu', font=fl, fill='#1E7A3C')
    d.text((176, 200), 'Không nháy, không mất\nchữ khi bé còn nhìn.', font=fl, fill='#22304A')
    return t


if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    tiles = []
    for n in NAME:
        K = 1; im = screen(n); im.save(os.path.join(C, f'lesson-{n}.png'))      # dung pixel 320 x 240
        K = 3; im3 = screen(n); im3.save(os.path.join(C, f'lesson-{n}-x3.png'))  # ban phong to de xem
        tiles.append((n, im3))
    TW, TH, PAD, LH = 384, 288, 14, 54
    sheet = Image.new('RGB', (3 * TW + 4 * PAD, 2 * (TH + LH) + 3 * PAD + 44), '#F4EFE6')
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 12), 'Cú Bông – màn BÀI HỌC ĐỌC: bố cục cố định, chữ liên tục (mockup 320×240, chờ duyệt)', font=ImageFont.truetype(LBL, 22), fill='#22304A')
    for i, (n, im) in enumerate(tiles + [('cmp', None)]):
        x = PAD + (i % 3) * (TW + PAD); y = 44 + PAD + (i // 3) * (TH + LH + PAD)
        if im is not None:
            sheet.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
            t, s = NAME[n]
        else:
            sheet.paste(compare_tile(TW, TH), (x, y)); t, s = 'So sánh hiện tại / mới', 'trên: hiện tại (thẻ rồi mắt to) – dưới: mới'
        d.text((x, y + TH + 6), t, font=ImageFont.truetype(LBL, 18), fill='#22304A')
        d.text((x, y + TH + 30), s, font=ImageFont.truetype(LBL, 12), fill='#5A6273')
    sheet.save(os.path.join(HERE, 'contact-sheet-lesson.png'))
    print('ok', sheet.size)
