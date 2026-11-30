"""Mockup man Cu Bong xoay quanh logo chu STLAB (TFT 320 x 240 ngang) - 2026-11-30, cho Tuan duyet.
Tuan: "bieu tuong mac dinh la chu STLAB, thiet ke giao dien quanh logo cua Lab".
Huong de xuat "Chu song": 5 chu S-T-L-A-B la nhan vat, doi mau + chuyen dong theo trang thai (thay doi mat).
Chua co file logo that -> chu dung bang Segoe UI Black (chi minh hoa; ban that: font OFL hoac logo SVG Tuan gui - TODO).
Ra: concepts/logo-*.png (320x240 dung pixel) + contact-sheet-logo.png.   Chay: python make_screen_logo.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'concepts')
LBL = os.path.join(HERE, '..', '..', '..', 'studio', 'design', 'fonts', 'BeVietnamPro-Bold.ttf')
WORD_FONT, EMO = 'C:/Windows/Fonts/seguibl.ttf', 'C:/Windows/Fonts/seguiemj.ttf'
BG, BTN, INK = '#0A0F18', '#1E2A40', '#22304A'
BLUE, YEL, PINK, GREEN, ORANGE, LAV, GREY = '#4FC3F7', '#FFC83D', '#FF7FB0', '#5BD27A', '#FF8A3D', '#A99BE0', '#7A8699'
BRAND = [BLUE, YEL, GREEN, ORANGE, PINK]          # S T L A B - moi chu 1 mau (mau trang thai cua Cu Bong)
S = 3                                              # ve x3 roi thu nho -> 320x240
W, H = 320, 240


def f(path, px):
    return ImageFont.truetype(path, max(1, int(round(px * S))))


def canvas():
    im = Image.new('RGB', (W * S, H * S), BG)
    return im, ImageDraw.Draw(im)


def mix(c, a, bg=BG):
    """pha mau c len nen voi do dam a (0..1)."""
    c = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(int(b[i] + (c[i] - b[i]) * a) for i in range(3))


def word(im, cx, cy, px, cols, dy=None, scale=None, glow=0.0):
    """Ve STLAB tung chu. cols: 1 mau hoac 5 mau; dy: lech doc tung chu (px); scale: ti le tung chu; glow: quang mo."""
    cols = cols if isinstance(cols, (list, tuple)) else [cols] * 5
    dy = dy or [0] * 5; scale = scale or [1] * 5
    d = ImageDraw.Draw(im)
    fo = f(WORD_FONT, px); gap = -0.02 * px * S
    widths = [d.textlength(ch, font=f(WORD_FONT, px * scale[i])) for i, ch in enumerate('STLAB')]
    x = cx * S - (sum(widths) + gap * 4) / 2
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    for i, ch in enumerate('STLAB'):
        fi = f(WORD_FONT, px * scale[i])
        ld.text((x + widths[i] / 2, (cy + dy[i]) * S), ch, font=fi, fill=cols[i], anchor='mm')
        x += widths[i] + gap
    if glow:
        g = layer.filter(ImageFilter.GaussianBlur(10 * S)); a = g.split()[3].point(lambda v: int(v * glow))
        g.putalpha(a); im.paste(g, (0, 0), g)
    im.paste(layer, (0, 0), layer)
    return fo


def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        rr = r if k % 2 == 0 else r * 0.3; a = math.pi / 4 * k - math.pi / 2
        pts.append(((cx + rr * math.cos(a)) * S, (cy + rr * math.sin(a)) * S))
    d.polygon(pts, fill=col)


def bars(d, cx, cy, hs, col, w=8, gap=6):
    n = len(hs); x0 = cx - (n * w + (n - 1) * gap) / 2
    for i, h in enumerate(hs):
        x = x0 + i * (w + gap)
        d.rounded_rectangle([x * S, (cy - h / 2) * S, (x + w) * S, (cy + h / 2) * S], w / 2 * S, fill=col)


def rrect(d, x0, y0, x1, y1, r, **kw):
    if 'width' in kw:
        kw['width'] = int(kw['width'] * S)
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, **kw)


def emoji(im, ch, cx, cy, px):
    d = ImageDraw.Draw(im); fo = f(EMO, px)
    b = d.textbbox((0, 0), ch, font=fo, embedded_color=True)
    d.text((cx * S - (b[0] + b[2]) / 2, cy * S - (b[1] + b[3]) / 2), ch, font=fo, embedded_color=True)


def zz(d, x, y, sz, col):
    p = [(x, y), (x + sz, y), (x, y + sz), (x + sz, y + sz)]
    d.line([(a * S, b * S) for a, b in p], fill=col, width=int(3 * S), joint='curve')


def eyes(d, cy, r, col, gap=1.55):
    for ex in (160 - r * gap, 160 + r * gap):
        d.ellipse([(ex - r) * S, (cy - r) * S, (ex + r) * S, (cy + r) * S], fill=col)
        d.ellipse([(ex - r * .5) * S, (cy - r * .5 + 3) * S, (ex + r * .5) * S, (cy + r * .5 + 3) * S], fill='#14203A')
        d.ellipse([(ex + r * .25) * S, (cy - r * .6) * S, (ex + r * .6) * S, (cy - r * .25) * S], fill='white')


def side_buttons(im, d):
    """Nut man chinh (da duyet 2.5.2.13): trai am luong +/- + vach; phai qua bai, chu de, lui bai, ngu."""
    for y0, sym in ((10, '+'), (220 - 70 + 0, '-')):
        rrect(d, 8, y0, 52, y0 + 44 if sym == '+' else y0 + 60, 12, fill=BTN)
    rrect(d, 8, 10, 52, 54, 12, fill=BTN); rrect(d, 8, 176, 52, 220, 12, fill=BTN)
    d.rectangle([0, 0, 0, 0])
    emoji(im, '\U0001F509', 24, 32, 14); d.text((42 * S, 32 * S), '+', font=f(LBL, 18), fill='white', anchor='mm')
    emoji(im, '\U0001F508', 24, 198, 14); d.text((42 * S, 197 * S), '–', font=f(LBL, 18), fill='white', anchor='mm')
    for i, c in enumerate([GREEN, GREEN, YEL, mix(GREY, .4), mix(GREY, .4)]):
        rrect(d, 25, 150 - i * 18, 35, 162 - i * 18, 3, fill=c)
    for i, ch in enumerate(['\u23ED', '\U0001F4DA', '\u23EE', '\U0001F319']):
        y = 10 + i * 56; rrect(d, 268, y, 312, y + 44, 12, fill=BTN); emoji(im, ch, 290, y + 22, 20)


# ---------------------------------------------------------------- man hinh
def screen(name):
    im, d = canvas()
    if name == 'boot':
        word(im, 160, 108, 84, BRAND, glow=.35)
        d.text((160 * S, 158 * S), 'STEAM LAB · ĐỨC TRỌNG', font=f(LBL, 13), fill=mix('#FFFFFF', .55), anchor='mm')
        for i in range(3):
            c = BRAND[i] if i < 2 else mix(GREY, .4)
            d.ellipse([(148 + i * 12 - 3) * S, 196 * S, (148 + i * 12 + 3) * S, 202 * S], fill=c)
    elif name == 'idle':
        word(im, 160, 116, 84, BRAND, glow=.25)
        star(d, 252, 66, 7, mix('#FFFFFF', .9))                     # lap lanh tren chu B, chay qua tung chu
        d.ellipse([140 * S, 182 * S, 180 * S, 186 * S], fill=mix('#FFFFFF', .15))   # bong do
    elif name == 'listen':
        rrect(d, 6, 6, 314, 234, 22, outline=mix(BLUE, .8), width=4)
        word(im, 160, 100, 80, BLUE, glow=.45)
        bars(d, 160, 178, [10, 22, 36, 26, 14, 30, 18], BLUE)
    elif name == 'speak':
        word(im, 160, 106, 80, YEL, dy=[-8, 4, -12, 6, -4], glow=.4)
        bars(d, 160, 182, [8, 14, 10, 18, 8], mix(YEL, .6), w=10, gap=8)
    elif name == 'think':
        word(im, 160, 112, 80, [mix(GREY, .55)] * 2 + [BLUE] + [mix(GREY, .55)] * 2, scale=[1, 1, 1.12, 1, 1])
        for i in range(3):
            d.ellipse([(146 + i * 14 - 4) * S, 176 * S, (146 + i * 14 + 4) * S, 184 * S],
                      fill=BLUE if i == 1 else mix(BLUE, .35))
    elif name == 'praise':
        word(im, 160, 122, 80, PINK, dy=[-6, -14, -18, -14, -6], scale=[1.05] * 5, glow=.5)
        for cx, cy, r, c in ((160, 36, 16, YEL), (36, 52, 10, YEL), (288, 44, 12, YEL), (58, 196, 8, PINK), (266, 200, 9, PINK)):
            star(d, cx, cy, r, c)
    elif name == 'sleep':
        word(im, 160, 136, 64, mix(LAV, .35))
        zz(d, 236, 56, 18, mix(LAV, .55)); zz(d, 264, 34, 12, mix(LAV, .45))
    elif name == 'error':
        word(im, 160, 106, 80, mix(GREY, .6))
        cx, cy = 160, 196                                            # Wi-Fi gach cheo
        for r in (30, 20, 10):
            d.arc([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], 225, 315, fill=GREY, width=int(4 * S))
        d.line([((cx - 22) * S, (cy - 34) * S), ((cx + 22) * S, (cy + 2) * S)], fill=ORANGE, width=int(4 * S))
    elif name == 'wifi':
        word(im, 160, 52, 52, BRAND)
        rrect(d, 20, 96, 300, 224, 14, fill=BTN)
        d.text((36 * S, 112 * S), 'Cài Wi-Fi cho Cú Bông', font=f(LBL, 15), fill='white')
        d.text((36 * S, 142 * S), '1. Nối Wi-Fi:  <tên máy>', font=f(LBL, 13), fill=mix('#FFFFFF', .8))
        d.text((36 * S, 166 * S), '2. Mở:  <địa chỉ cài đặt>', font=f(LBL, 13), fill=mix('#FFFFFF', .8))
        d.text((36 * S, 196 * S), '(dành cho người lớn)', font=f(LBL, 11), fill=mix('#FFFFFF', .5))
    elif name == 'home':
        side_buttons(im, d)
        word(im, 160, 112, 50, BRAND, glow=.25)
        star(d, 202, 84, 5, mix('#FFFFFF', .9))
    elif name == 'lesson':
        rrect(d, 6, 4, 46, 40, 10, fill=BTN); emoji(im, '\U0001F50A', 26, 22, 20)
        word(im, 160, 22, 30, YEL, dy=[-2, 1, -3, 1, -1])           # dai tren: STLAB nho thay mat nho, doi mau theo trang thai
        rrect(d, 10, 46, 310, 140, 16, fill='#FFF3DF'); emoji(im, '\U0001F95B', 160, 69, 34)
        fo = ImageFont.truetype('C:/Windows/Fonts/comicbd.ttf', 48 * S)
        d.text((160 * S, 117 * S), 'milk', font=fo, fill=INK, anchor='mm')
        rrect(d, 10, 146, 310, 232, 16, fill='#FFF3DF')
        fo = ImageFont.truetype('C:/Windows/Fonts/comicbd.ttf', 50 * S)
        d.text((40 * S, 189 * S), 'I', font=fo, fill=INK, anchor='lm')
        d.text((80 * S, 189 * S), 'like', font=fo, fill=ORANGE, anchor='lm')
        d.text((190 * S, 189 * S), 'milk.', font=fo, fill='#A9A394', anchor='lm')
    elif name == 'hybrid':
        eyes(d, 100, 52, BLUE)
        word(im, 160, 204, 28, mix('#FFFFFF', .35))
    return im.resize((W, H), Image.LANCZOS)


NAME = {
    'boot': ('1. Khởi động', 'STLAB 5 màu sáng dần + dòng STEAM LAB'),
    'idle': ('2. Chờ = MẶC ĐỊNH', 'Chữ STLAB, ánh sao chạy qua từng chữ, chữ "thở"'),
    'listen': ('3. Nghe bé nói', 'Chữ xanh + viền thở; vạch nhảy theo giọng bé'),
    'speak': ('4. Cô nói', 'Chữ vàng nhún sóng theo tiếng cô'),
    'think': ('5. Đang nghĩ / kết nối', 'Chữ xám, 1 chữ sáng xanh chạy từ S tới B'),
    'praise': ('6. Khen', 'Chữ hồng nảy lên + sao, 2,5 s rồi về'),
    'sleep': ('7. Ngủ', 'STLAB tím mờ nhỏ + Zz, đèn nền 8 %'),
    'error': ('8. Mất mạng', 'Chữ xám + biểu tượng Wi-Fi gạch'),
    'wifi': ('9. Cài Wi-Fi (người lớn)', 'Logo nhỏ trên, hướng dẫn dưới'),
    'home': ('10. Màn có nút', 'Thay đôi mắt giữa bằng STLAB, nút giữ nguyên'),
    'lesson': ('11. Bài học đọc', 'Dải trên: STLAB nhỏ đổi màu thay mắt nhỏ'),
    'hybrid': ('PHƯƠNG ÁN B: lai', 'STLAB khi chờ/ngủ; khi trò chuyện vẫn hiện mắt'),
}

if __name__ == '__main__':
    os.makedirs(C, exist_ok=True)
    tiles = []
    for n in NAME:
        im = screen(n); im.save(os.path.join(C, f'logo-{n}.png')); tiles.append((n, im))
    TW, TH, PAD, LH, COLS = 400, 300, 16, 58, 4
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new('RGB', (COLS * TW + (COLS + 1) * PAD, rows * (TH + LH + PAD) + PAD + 50), '#F4EFE6')
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 14), 'Cú Bông – giao diện quanh logo STLAB, hướng "Chữ sống" (mockup 320×240, chờ duyệt)',
           font=ImageFont.truetype(LBL, 24), fill='#22304A')
    for i, (n, im) in enumerate(tiles):
        x = PAD + (i % COLS) * (TW + PAD); y = 50 + PAD + (i // COLS) * (TH + LH + PAD)
        sheet.paste(im.resize((TW, TH), Image.LANCZOS), (x, y))
        if n in ('idle', 'hybrid'):
            ImageDraw.Draw(sheet).rectangle([x - 4, y - 4, x + TW + 3, y + TH + 3], outline='#E0533D' if n == 'idle' else '#8A94A6', width=4)
        t, s = NAME[n]
        d.text((x, y + TH + 6), t, font=ImageFont.truetype(LBL, 19), fill='#22304A')
        d.text((x, y + TH + 32), s, font=ImageFont.truetype(LBL, 13), fill='#5A6273')
    sheet.save(os.path.join(HERE, 'contact-sheet-logo.png'))
    small = sheet.resize((1200, int(sheet.height * 1200 / sheet.width)), Image.LANCZOS)
    small.save(os.path.join(HERE, 'contact-sheet-logo-small.png'))
    print('ok', sheet.size)
