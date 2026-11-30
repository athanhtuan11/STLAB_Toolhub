"""Logo STLab cho thiet bi tre em (Cu Bong...) - 2026-11-30, Claude tu thiet ke theo Tuan ("tu design cho toi", giu 5 mau).
3 phuong an, deu dung chu Figtree Black (OFL-1.1) + 5 mau trang thai Cu Bong:
  blocks  : 5 khoi gach bo goc nghieng xen ke, chu trang  -> maker / STEAM / xep hinh
  owl     : dau cu (tai nhon, 2 mat giong mat tren man) + chu STLAB 5 mau -> mat logo = mat Cu Bong
  circuit : chu STLAB 5 mau + duong mach in noi 5 cham  -> dien tu nhung
Dung lam module: logo(kind, h, layout='row'|'stack', bg=...) -> anh RGBA.   Chay: python make_logo.py -> sheet duyet.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', 'fonts', 'Figtree-Black.ttf')
LBL = os.path.join(HERE, '..', 'fonts', 'BeVietnamPro-Bold.ttf')
BLUE, YEL, GREEN, ORANGE, PINK = '#4FC3F7', '#FFC83D', '#5BD27A', '#FF8A3D', '#FF7FB0'
FIVE = [BLUE, YEL, GREEN, ORANGE, PINK]          # S T L A B
NAVY, PUPIL, DARK, CREAM = '#22304A', '#14203A', '#0A0F18', '#F4EFE6'
APRICOT = '#FFB067'                                # dau cu (mau "mo" cua vo Cu Bong)


def _font(px):
    return ImageFont.truetype(FONT, max(1, int(px)))


def wordmark(h, cols=FIVE, track=-0.03):
    """Chu STLAB cao chu hoa = h px. Tra RGBA cat sat."""
    fo = _font(h / 0.72)                           # Figtree: chu hoa ~0,72 em
    d = ImageDraw.Draw(Image.new('RGB', (4, 4)))
    ws = [d.textlength(c, font=fo) for c in 'STLAB']; tr = track * fo.size
    W = int(sum(ws) + tr * 4 + h); im = Image.new('RGBA', (W, int(h * 1.6)), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
    x = h / 2
    for i, c in enumerate('STLAB'):
        dd.text((x, h * 1.3), c, font=fo, fill=cols[i] if isinstance(cols, list) else cols, anchor='ls'); x += ws[i] + tr
    return im.crop(im.getbbox())


def owl_head(s, eye=BLUE, head=APRICOT, look=(0, 0), closed=False, balls=True):
    """Dau cu vuong bo goc + 2 tai, canh s px. Mat = cung kieu mat tren man (tron, con nguoi, diem sang)."""
    k = 4; S = s * k
    im = Image.new('RGBA', (S, int(S * 1.12)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = S * 0.16
    d.polygon([(S * .04, top + S * .30), (S * .10, 0), (S * .42, top + S * .02)], fill=head)      # tai trai
    d.polygon([(S * .96, top + S * .30), (S * .90, 0), (S * .58, top + S * .02)], fill=head)      # tai phai
    d.rounded_rectangle([0, top, S, top + S * .92], S * .30, fill=head)
    r = S * .21
    for cx in (S * .29, S * .71):
        cy = top + S * .42
        if closed:                                   # mat nham = cung cuoi xuong
            d.arc([cx - r, cy - r * .9, cx + r, cy + r * .5], 20, 160, fill=PUPIL, width=int(S * .045)); continue
        if not balls:                                # firmware: tu ve mat (de chop/liec/phong to)
            continue
        d.ellipse([cx - r - S * .035, cy - r - S * .035, cx + r + S * .035, cy + r + S * .035], fill=CREAM)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=eye)
        px, py = cx + look[0] * r * .3, cy + r * .12 + look[1] * r * .3
        d.ellipse([px - r * .5, py - r * .5, px + r * .5, py + r * .5], fill=PUPIL)
        d.ellipse([cx + r * .22, cy - r * .62, cx + r * .6, cy - r * .24], fill='white')
    by = top + S * .62
    d.polygon([(S * .44, by), (S * .56, by), (S * .5, by + S * .13)], fill=YEL)                  # mo
    return im.resize((s, int(s * 1.12)), Image.LANCZOS)


def blocks(h, cols=FIVE, letter='white'):
    """5 khoi gach canh h, nghieng xen ke +-5 do, lech doc nhe."""
    k = 4; t = h * k; fo = _font(t * 0.62 / 0.72)
    gap = t * 0.10; W = int(5 * t + 4 * gap + t * .4); im = Image.new('RGBA', (W, int(t * 1.4)), (0, 0, 0, 0))
    for i, c in enumerate('STLAB'):
        tile = Image.new('RGBA', (int(t), int(t)), (0, 0, 0, 0)); td = ImageDraw.Draw(tile)
        td.rounded_rectangle([0, 0, t - 1, t - 1], t * .24, fill=cols[i])
        hl = '#%02X%02X%02X' % tuple(int(int(cols[i][j:j + 2], 16) * .6 + 255 * .4) for j in (1, 3, 5))
        td.rounded_rectangle([t * .14, t * .07, t * .86, t * .15], t * .04, fill=hl)   # anh bong tren
        td.text((t / 2, t * .53), c, font=fo, fill=letter, anchor='mm')
        tile = tile.rotate((-5, 4, -3, 5, -4)[i], resample=Image.BICUBIC, expand=True)
        x = int(t * .2 + i * (t + gap) - (tile.width - t) / 2); y = int(t * .2 + (0, -.05, .04, -.04, .02)[i] * t - (tile.height - t) / 2)
        im.alpha_composite(tile, (x, y))
    im = im.crop(im.getbbox())
    return im.resize((int(im.width / k), int(im.height / k)), Image.LANCZOS)


def circuit(h, cols=FIVE, trace='#8A94A6'):
    wm = wordmark(h, cols); k = 1
    W, Hh = wm.width + int(h * .6), wm.height + int(h * .62)
    im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); im.alpha_composite(wm, (int(h * .3), 0)); d = ImageDraw.Draw(im)
    y = wm.height + h * .30; lw = max(2, int(h * .07)); r = h * .11
    xs = [int(h * .3) + wm.width * (i + .5) / 5 for i in range(5)]
    d.line([(h * .05, y), (W - h * .05, y)], fill=trace, width=lw)
    for i, x in enumerate(xs):
        d.line([(x, wm.height + h * .06), (x, y)], fill=trace, width=lw)
        d.ellipse([x - r, y - r, x + r, y + r], fill=cols[i])
    for x in (h * .05, W - h * .05):
        d.ellipse([x - r * .8, y - r * .8, x + r * .8, y + r * .8], outline=trace, width=lw)
    return im


def logo(kind, h, layout='row', cols=FIVE):
    """h = chieu cao chu hoa (px). layout 'stack' = bieu tuong tren, chu duoi (man 320x240)."""
    if kind == 'blocks':
        return blocks(h * (0.95 if layout == 'row' else 1.0), cols)
    if kind == 'circuit':
        return circuit(h, cols)
    wm = wordmark(h, cols); head = owl_head(int(h * (1.55 if layout == 'row' else 1.9)))
    if layout == 'row':
        g = int(h * .35); W = head.width + g + wm.width; Hh = max(head.height, wm.height)
        im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
        im.alpha_composite(head, (0, (Hh - head.height) // 2)); im.alpha_composite(wm, (head.width + g, (Hh - wm.height) // 2 + int(h * .08)))
    else:
        g = int(h * .30); W = max(head.width, wm.width); Hh = head.height + g + wm.height
        im = Image.new('RGBA', (W, Hh), (0, 0, 0, 0))
        im.alpha_composite(head, ((W - head.width) // 2, 0)); im.alpha_composite(wm, ((W - wm.width) // 2, head.height + g))
    return im


def place(bg, im, cx, cy):
    bg.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


NAMES = {
    'owl': ('A. Cú + chữ (khuyến nghị)', 'Mắt logo = mắt trên màn: chờ là logo, nói chuyện thì mắt phóng to ra'),
    'blocks': ('B. Khối gạch', 'Xếp hình / maker; rõ nhất ở cỡ nhỏ, nhưng không gắn với Cú Bông'),
    'circuit': ('C. Mạch in', 'Điện tử nhúng; chấm nhỏ khó thấy trên màn 2,8"'),
}

if __name__ == '__main__':
    TW, TH, PAD, LH = 520, 300, 18, 60
    sheet = Image.new('RGBA', (3 * TW + 4 * PAD, 3 * (TH + LH + PAD) + 70), CREAM)
    d = ImageDraw.Draw(sheet)
    d.text((PAD, 18), 'Logo STLab – 3 phương án, 5 màu (cột: nền tối · nền sáng · màn Cú Bông 320×240 lúc chờ)',
           font=ImageFont.truetype(LBL, 24), fill=NAVY)
    os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
    for r, kind in enumerate(NAMES):
        y = 70 + r * (TH + LH + PAD)
        dark = Image.new('RGBA', (TW, TH), DARK); place(dark, logo(kind, 64), TW / 2, TH / 2)
        light = Image.new('RGBA', (TW, TH), '#FFFFFF')
        place(light, logo(kind, 64, cols=FIVE if kind != 'circuit' else FIVE), TW / 2, TH / 2)
        scr = Image.new('RGBA', (320, 240), DARK)
        place(scr, logo(kind, 44 if kind != 'owl' else 40, 'stack'), 160, 120)
        scr.save(os.path.join(HERE, 'out', f'logo-{kind}-screen.png'))
        logo(kind, 160).save(os.path.join(HERE, 'out', f'logo-{kind}.png'))
        for c, im in enumerate((dark, light, scr.resize((400, 300), Image.LANCZOS))):
            x = PAD + c * (TW + PAD); sheet.alpha_composite(im, (x + (TW - im.width) // 2, y))
        t, s = NAMES[kind]
        d.text((PAD, y + TH + 6), t, font=ImageFont.truetype(LBL, 20), fill=NAVY)
        d.text((PAD, y + TH + 34), s, font=ImageFont.truetype(LBL, 14), fill='#5A6273')
    sheet.convert('RGB').save(os.path.join(HERE, 'contact-sheet-logo.png'))
    print('ok', sheet.size)
