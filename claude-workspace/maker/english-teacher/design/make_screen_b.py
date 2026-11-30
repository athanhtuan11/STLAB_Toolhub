"""Mockup man Cu Bong PHUONG AN B (lai) - 2026-11-30, Tuan chon B + logo Claude tu thiet ke, giu 5 mau.
Chờ / khoi dong / ngu / mat mang = LOGO STLab (dau cu + chu 5 mau, studio/design/brand/make_logo.py).
Tro chuyen (nghe / noi / khen / nghi) = doi mat to nhu spec-display.md 2.1, them chu STLAB nho 5 mau o day.
Chuyen: bam nut -> mat cu trong logo phong to thanh doi mat (300 ms); het phien -> mat thu nho ve logo.
Ra: concepts/b-*.png (320x240) + contact-sheet-b.png.   Chay: python make_screen_b.py
"""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'concepts')
BRAND = os.path.join(HERE, '..', '..', '..', 'studio', 'design', 'brand'); sys.path.insert(0, BRAND)
import make_logo as L  # noqa: E402

LBL = L.LBL
BG, BTN = '#0A0F18', '#1E2A40'
BLUE, YEL, PINK, GREEN, ORANGE, LAV, GREY = '#4FC3F7', '#FFC83D', '#FF7FB0', '#5BD27A', '#FF8A3D', '#A99BE0', '#7A8699'
S = 3


def mix(c, a, bg=BG):
    c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(int(b[i] + (c[i] - b[i]) * a) for i in range(3))


def canvas():
    im = Image.new('RGBA', (320 * S, 240 * S), BG)
    return im, ImageDraw.Draw(im)


def put(im, sub, cx, cy, alpha=1.0):
    if alpha < 1:
        a = sub.split()[3].point(lambda v: int(v * alpha)); sub = sub.copy(); sub.putalpha(a)
    im.alpha_composite(sub, (int(cx * S - sub.width / 2), int(cy * S - sub.height / 2)))


def logo_stack(h=40, cols=L.FIVE, **owl):
    wm = L.wordmark(h * S, cols); head = L.owl_head(int(h * 1.9 * S), **owl)
    g = int(h * .30 * S); W = max(head.width, wm.width)
    im = Image.new('RGBA', (W, head.height + g + wm.height), (0, 0, 0, 0))
    im.alpha_composite(head, ((W - head.width) // 2, 0)); im.alpha_composite(wm, ((W - wm.width) // 2, head.height + g))
    return im


def mini_brand(im, cy=222):
    put(im, L.wordmark(13 * S), 160, cy)


def eyes(d, cy, col, rx=72, ry=72, look=(0, 0), arc=False):
    for ex in (77, 243):
        d.ellipse([(ex - rx) * S, (cy - ry) * S, (ex + rx) * S, (cy + ry) * S], fill=col)
        px, py = ex + look[0], cy + 6 + look[1]
        d.ellipse([(px - rx / 2) * S, (py - ry / 2) * S, (px + rx / 2) * S, (py + ry / 2) * S], fill='#14203A')
        hx, hy = ex + 24 + look[0], cy - 24 + look[1]
        d.ellipse([(hx - 10) * S, (hy - 10) * S, (hx + 10) * S, (hy + 10) * S], fill='white')
        if arc:
            d.arc([(ex - 84) * S, (cy - 84) * S, (ex + 84) * S, (cy + 84) * S], 200, 340, fill=col, width=5 * S)


def star(d, cx, cy, r, col):
    pts = [((cx + (r if k % 2 == 0 else r * .3) * math.cos(math.pi / 4 * k - math.pi / 2)) * S,
            (cy + (r if k % 2 == 0 else r * .3) * math.sin(math.pi / 4 * k - math.pi / 2)) * S) for k in range(8)]
    d.polygon(pts, fill=col)


def zz(d, x, y, sz, col):
    d.line([(a * S, b * S) for a, b in ((x, y), (x + sz, y), (x, y + sz), (x + sz, y + sz))], fill=col, width=3 * S, joint='curve')


def emoji(im, ch, cx, cy, px):
    d = ImageDraw.Draw(im); fo = ImageFont.truetype('C:/Windows/Fonts/seguiemj.ttf', px * S)
    b = d.textbbox((0, 0), ch, font=fo, embedded_color=True)
    d.text((cx * S - (b[0] + b[2]) / 2, cy * S - (b[1] + b[3]) / 2), ch, font=fo, embedded_color=True)


def rr(d, x0, y0, x1, y1, r, **kw):
    if 'width' in kw:
        kw['width'] *= S
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, **kw)


def buttons(im, d):
    rr(d, 8, 10, 52, 54, 12, fill=BTN); rr(d, 8, 176, 52, 220, 12, fill=BTN)
    emoji(im, '\U0001F509', 24, 32, 14); d.text((42 * S, 32 * S), '+', font=ImageFont.truetype(LBL, 18 * S), fill='white', anchor='mm')
    emoji(im, '\U0001F508', 24, 198, 14); d.text((42 * S, 197 * S), '–', font=ImageFont.truetype(LBL, 18 * S), fill='white', anchor='mm')
    for i, c in enumerate([GREEN, GREEN, YEL, mix(GREY, .4), mix(GREY, .4)]):
        rr(d, 25, 150 - i * 18, 35, 162 - i * 18, 3, fill=c)
    for i, ch in enumerate(['\u23ED', '\U0001F4DA', '\u23EE', '\U0001F319']):
        y = 10 + i * 56; rr(d, 268, y, 312, y + 44, 12, fill=BTN); emoji(im, ch, 290, y + 22, 20)


def screen(n):
    im, d = canvas()
    if n == 'boot':
        put(im, logo_stack(40), 160, 104)
        d.text((160 * S, 196 * S), 'STEAM LAB · ĐỨC TRỌNG', font=ImageFont.truetype(LBL, 12 * S), fill=mix('#FFFFFF', .5), anchor='mm')
        for i in range(3):
            d.ellipse([(148 + i * 12 - 3) * S, 216 * S, (148 + i * 12 + 3) * S, 222 * S], fill=L.FIVE[i] if i < 2 else mix(GREY, .4))
    elif n == 'idle':
        put(im, logo_stack(40, look=(.6, -.3)), 160, 116)
    elif n == 'wake':                          # khung giua cua hieu ung: dau cu mo dan, mat phong to
        put(im, logo_stack(40), 160, 116, alpha=.25)
        for ex in (118, 202):
            r = 40
            d.ellipse([(ex - r) * S, (110 - r) * S, (ex + r) * S, (110 + r) * S], fill=BLUE)
            d.ellipse([(ex - r / 2) * S, (113 - r / 2) * S, (ex + r / 2) * S, (113 + r / 2) * S], fill='#14203A')
            d.ellipse([(ex + 9) * S, (93) * S, (ex + 21) * S, (105) * S], fill='white')
    elif n == 'listen':
        eyes(d, 112, BLUE, arc=True); mini_brand(im)
    elif n == 'speak':
        eyes(d, 112, YEL, rx=62, ry=82); mini_brand(im)
    elif n == 'praise':
        for ex in (77, 243):
            d.arc([(ex - 62) * S, (82) * S, (ex + 62) * S, (182) * S], 205, 335, fill=PINK, width=16 * S)
            cx = ex - 50 if ex < 160 else ex + 50
            d.ellipse([(cx - 22) * S, (152) * S, (cx + 22) * S, (176) * S], fill=mix(PINK, .45))
        for cx, cy, r in ((160, 40, 16), (30, 50, 10), (290, 45, 11)):
            star(d, cx, cy, r, YEL)
        mini_brand(im)
    elif n == 'think':
        eyes(d, 112, mix(BLUE, .85), look=(14, -14)); mini_brand(im)
    elif n == 'sleep':
        put(im, logo_stack(34, cols=[mix(c, .35) for c in L.FIVE], closed=True, head=mix(L.APRICOT, .35)), 160, 128)
        zz(d, 222, 40, 18, mix(LAV, .55)); zz(d, 250, 20, 12, mix(LAV, .45))
    elif n == 'error':
        put(im, logo_stack(36, cols=[mix(GREY, .7)] * 5, head=mix(GREY, .6), look=(0, .8), eye=mix(GREY, .9)), 160, 104)
        cx, cy = 160, 214
        for r in (18, 11, 4):
            d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], 225, 315, fill=GREY, width=3 * S)
        d.line([((cx - 13) * S, (cy - 20) * S), ((cx + 13) * S, (cy + 2) * S)], fill=ORANGE, width=3 * S)
    elif n == 'home':
        buttons(im, d); put(im, logo_stack(28), 160, 112)
    elif n == 'home-talk':
        buttons(im, d)
        for ex in (114, 206):
            r = 38; d.ellipse([(ex - r) * S, (110 - r) * S, (ex + r) * S, (110 + r) * S], fill=BLUE)
            d.ellipse([(ex - r / 2) * S, (113 - r / 2) * S, (ex + r / 2) * S, (113 + r / 2) * S], fill='#14203A')
            d.ellipse([(ex + 8) * S, 92 * S, (ex + 20) * S, 104 * S], fill='white')
        put(im, L.wordmark(12 * S), 160, 206)
    elif n == 'wifi':
        head = L.owl_head(44 * S); put(im, head, 112, 46); put(im, L.wordmark(22 * S), 190, 50)
        rr(d, 20, 96, 300, 224, 14, fill=BTN)
        fo = lambda px: ImageFont.truetype(LBL, px * S)
        d.text((36 * S, 110 * S), 'Cài Wi-Fi cho Cú Bông', font=fo(15), fill='white')
        d.text((36 * S, 140 * S), '1. Nối Wi-Fi:  <tên máy>', font=fo(13), fill=mix('#FFFFFF', .8))
        d.text((36 * S, 164 * S), '2. Mở:  <địa chỉ cài đặt>', font=fo(13), fill=mix('#FFFFFF', .8))
        d.text((36 * S, 196 * S), '(dành cho người lớn)', font=fo(11), fill=mix('#FFFFFF', .5))
    return im.resize((320, 240), Image.LANCZOS).convert('RGB')


NAME = {
    'boot': ('1. Khởi động', 'Logo hiện dần, cú chớp mắt 1 lần'),
    'idle': ('2. Chờ = MẶC ĐỊNH', 'Logo STLab; cú chớp mắt, liếc ngẫu nhiên 3–6 s'),
    'wake': ('3. Bấm nút: Cú thức dậy', 'Mắt cú phóng to ra thành đôi mắt (300 ms)'),
    'listen': ('4. Nghe bé nói', 'Mắt xanh + cung thở (như cũ), chữ STLAB nhỏ ở đáy'),
    'speak': ('5. Cô nói', 'Mắt vàng co giãn theo tiếng (như cũ)'),
    'praise': ('6. Khen', 'Mắt cười hồng + sao, 2,5 s rồi về'),
    'think': ('7. Đang nghĩ', 'Mắt liếc lên phải, quét qua lại'),
    'sleep': ('8. Ngủ', 'Logo mờ, cú nhắm mắt + Zz, đèn nền 8 %'),
    'error': ('9. Mất mạng', 'Logo xám, cú nhìn xuống + Wi-Fi gạch'),
    'home': ('10. Màn có nút – chờ', 'Logo ở giữa, nút giữ nguyên'),
    'home-talk': ('11. Màn có nút – trò chuyện', 'Mắt như cũ, chữ STLAB nhỏ ở đáy'),
    'wifi': ('12. Cài Wi-Fi (người lớn)', 'Logo ngang trên, hướng dẫn dưới'),
}

if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    tiles = [(n, screen(n)) for n in NAME]
    for n, im in tiles:
        im.save(os.path.join(C, f'b-{n}.png'))
    TW, TH, PAD, LH, COLS = 400, 300, 16, 58, 4
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * TW + (COLS + 1) * PAD, rows * (TH + LH + PAD) + PAD + 50), '#F4EFE6')
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 14), 'Cú Bông – phương án B: logo STLab khi chờ/ngủ, đôi mắt khi trò chuyện (mockup 320×240, chờ duyệt)',
           font=ImageFont.truetype(LBL, 24), fill='#22304A')
    for i, (n, im) in enumerate(tiles):
        x = PAD + (i % COLS) * (TW + PAD); y = 50 + PAD + (i // COLS) * (TH + LH + PAD)
        sheet.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
        if n == 'idle':
            d.rectangle([x - 4, y - 4, x + TW + 3, y + TH + 3], outline='#E0533D', width=4)
        t, s = NAME[n]
        d.text((x, y + TH + 6), t, font=ImageFont.truetype(LBL, 19), fill='#22304A')
        d.text((x, y + TH + 32), s, font=ImageFont.truetype(LBL, 13), fill='#5A6273')
    sheet.save(os.path.join(HERE, 'contact-sheet-b.png'))
    sheet.resize((1200, int(sheet.height * 1200 / sheet.width)), Image.LANCZOS).save(os.path.join(HERE, 'contact-sheet-b-small.png'))
    print('ok', sheet.size)
