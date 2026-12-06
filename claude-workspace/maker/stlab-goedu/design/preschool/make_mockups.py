"""Mockup app mau giao tren iPad ngang (1640 x 1140 ~ 4:3, ve bang PIL, x2 chong rang cua) + the giay + contact sheet.
Chay: python make_mockups.py   (can concepts/model-*.png tu make_models.py)
Do dai that: iPad 10,9" ngang ~ 226 mm rong (TODO model iPad cua truong) -> 1640 px ~ 7,2 px/mm: o lenh 190 px ~ 26 mm.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[3] / "studio" / "design" / "fonts"
CON = HERE / "concepts"
MOCK = HERE / "mockups"
S = 2
W, Hh = 1640, 1140
MIST, INK, PINE = "#ECF1EF", "#16231D", "#1E5A45"
C = {"move": "#2F7BE0", "ctrl": "#F2B320", "fx": "#8A55D0", "go": "#1F9D57", "stop": "#C0392B", "gray": "#C9D3CE"}
SHADOW = {"move": "#1D56A5", "ctrl": "#B98512", "fx": "#5E3A97", "go": "#136B3A", "stop": "#8A261B", "gray": "#9CA8A2"}


def font(w, s):
    return ImageFont.truetype(str(FONTS / ("BeVietnamPro-%s.ttf" % w)), int(s * S))


class Cv:
    def __init__(self, w=W, h=Hh, bg=MIST):
        self.im = Image.new("RGB", (w * S, h * S), bg)
        self.d = ImageDraw.Draw(self.im)

    def rr(self, b, r, fill=None, outline=None, width=0, dash=False):
        x0, y0, x1, y1 = [v * S for v in b]
        self.d.rounded_rectangle([x0, y0, x1, y1], r * S, fill=fill, outline=outline, width=width * S)

    def ell(self, b, fill=None, outline=None, width=0):
        self.d.ellipse([v * S for v in b], fill=fill, outline=outline, width=width * S)

    def poly(self, pts, fill):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)

    def line(self, pts, fill, width):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=int(width * S), joint="curve")
        for x, y in (p[0], p[-1]):
            r = width * S / 2
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def arc(self, box, a0, a1, fill, width):
        self.d.arc([v * S for v in box], a0, a1, fill=fill, width=int(width * S))

    def text(self, xy, t, f, fill=INK, anchor="la"):
        self.d.text((xy[0] * S, xy[1] * S), t, font=f, fill=fill, anchor=anchor)

    def paste(self, im, xy, size=None):
        size = size or im.size
        im = im.resize((size[0] * S, size[1] * S), Image.LANCZOS)
        self.im.paste(im, (xy[0] * S, xy[1] * S))

    def save(self, p, size=None):
        im = self.im.resize((self.im.width // S, self.im.height // S), Image.LANCZOS)
        if size:
            im = im.resize(size, Image.LANCZOS)
        im.save(p)
        return im


# ------------------------------------------------------------------- icons ---
def arrow(cv, cx, cy, s, a, col="white", wd=.2):
    """Mui ten tu (0,+s) len (0,-s) quay goc a (do, 0 = len)."""
    def R(x, y):
        t = math.radians(a)
        return cx + (x * math.cos(t) - y * math.sin(t)) * s, cy + (x * math.sin(t) + y * math.cos(t)) * s
    cv.poly([R(0, -.55), R(.42, -.08), R(-.42, -.08)], col)
    cv.poly([R(-wd, -.1), R(wd, -.1), R(wd, .5), R(-wd, .5)], col)


def turn(cv, cx, cy, s, right=True, col="white"):
    m = 1 if right else -1
    cv.line([(cx - m * .3 * s, cy + .55 * s), (cx - m * .3 * s, cy - .1 * s), (cx + m * .12 * s, cy - .1 * s)], col, .24 * s)
    t = [(cx + m * .1 * s, cy - .5 * s), (cx + m * .1 * s, cy + .3 * s), (cx + m * .62 * s, cy - .1 * s)]
    cv.poly(t, col)


def flag(cv, cx, cy, s):
    cv.line([(cx - .3 * s, cy + .6 * s), (cx - .3 * s, cy - .6 * s)], "#4B3A10", .12 * s)
    cv.poly([(cx - .26 * s, cy - .6 * s), (cx + .5 * s, cy - .3 * s), (cx - .26 * s, cy)], C["go"])


def repeat(cv, cx, cy, s, n=2):
    b = [cx - .5 * s, cy - .5 * s, cx + .5 * s, cy + .5 * s]
    cv.arc(b, 40, 320, "white", .17 * s)
    cv.poly([(cx + .38 * s, cy - .6 * s), (cx + .62 * s, cy - .18 * s), (cx + .1 * s, cy - .3 * s)], "white")
    cv.text((cx, cy + .02 * s), str(n), font("Bold", .55 * s), "white", "mm")


def sound(cv, cx, cy, s):
    cv.poly([(cx - .55 * s, cy - .2 * s), (cx - .3 * s, cy - .2 * s), (cx + .05 * s, cy - .5 * s), (cx + .05 * s, cy + .5 * s),
             (cx - .3 * s, cy + .2 * s), (cx - .55 * s, cy + .2 * s)], "white")
    for r in (.3, .55):
        cv.arc([cx + .05 * s - r * s, cy - r * s, cx + .05 * s + r * s, cy + r * s], -50, 50, "white", .13 * s)


def bulb(cv, cx, cy, s, on=True):
    cv.ell([cx - .38 * s, cy - .62 * s, cx + .38 * s, cy + .14 * s], fill="white")
    cv.poly([(cx - .22 * s, cy + .05 * s), (cx + .22 * s, cy + .05 * s), (cx + .16 * s, cy + .32 * s), (cx - .16 * s, cy + .32 * s)], "white")
    cv.rr([cx - .17 * s, cy + .36 * s, cx + .17 * s, cy + .52 * s], 4, fill="white")
    for a in (-50, 0, 50) if on else ():
        t = math.radians(a - 90)
        cv.line([(cx + math.cos(t) * .55 * s, cy - .24 * s + math.sin(t) * .55 * s),
                 (cx + math.cos(t) * .76 * s, cy - .24 * s + math.sin(t) * .76 * s)], "white", .1 * s)


def wag(cv, cx, cy, s):
    """Vay duoi: dia servo + thanh quet cung 2 dau mui ten."""
    cv.arc([cx - .62 * s, cy - .3 * s, cx + .62 * s, cy + .94 * s], 205, 335, "white", .13 * s)
    cv.poly([(cx - .62 * s, cy + .12 * s), (cx - .36 * s, cy + .22 * s), (cx - .6 * s, cy + .42 * s)], "white")
    cv.poly([(cx + .62 * s, cy + .12 * s), (cx + .36 * s, cy + .22 * s), (cx + .6 * s, cy + .42 * s)], "white")
    cv.line([(cx, cy + .56 * s), (cx + .24 * s, cy - .5 * s)], "white", .17 * s)
    cv.ell([cx - .13 * s, cy + .43 * s, cx + .13 * s, cy + .69 * s], fill="white")


def spin(cv, cx, cy, s):
    for k in range(3):
        t = math.radians(k * 120 - 90)
        pts = []
        for u in (0, .5, 1):
            a = t + .5 * math.sin(u * math.pi) * 0.0
        cv.line([(cx, cy), (cx + math.cos(t) * .55 * s, cy + math.sin(t) * .55 * s)], "white", .3 * s)
    cv.ell([cx - .14 * s, cy - .14 * s, cx + .14 * s, cy + .14 * s], fill=C["move"])
    cv.arc([cx - .74 * s, cy - .74 * s, cx + .74 * s, cy + .74 * s], 20, 120, "white", .1 * s)


def wait(cv, cx, cy, s):
    cv.poly([(cx - .4 * s, cy - .55 * s), (cx + .4 * s, cy - .55 * s), (cx, cy)], "white")
    cv.poly([(cx - .4 * s, cy + .55 * s), (cx + .4 * s, cy + .55 * s), (cx, cy)], "white")
    cv.rr([cx - .5 * s, cy - .62 * s, cx + .5 * s, cy - .5 * s], 3, fill="white")
    cv.rr([cx - .5 * s, cy + .5 * s, cx + .5 * s, cy + .62 * s], 3, fill="white")


def star(cv, cx, cy, r, fill="#F2B320", outline="#B98512"):
    pts = []
    for i in range(10):
        a = math.radians(-90 + i * 36)
        rr = r if i % 2 == 0 else r * .44
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    cv.poly(pts, outline)
    pts = [(cx + (x - cx) * .88, cy + (y - cy) * .88) for x, y in pts]
    cv.poly(pts, fill)


def check(cv, cx, cy, s, col="white"):
    cv.line([(cx - .5 * s, cy), (cx - .12 * s, cy + .4 * s), (cx + .55 * s, cy - .42 * s)], col, .26 * s)


def shape_badge(cv, cx, cy, r, kind, col="white", ring=None):
    """Dau cong: ● ■ ▲ ✦ (khop o cam tren khoi nao)."""
    if ring:
        cv.ell([cx - r - 3, cy - r - 3, cx + r + 3, cy + r + 3], fill=ring)
    if kind == "o":
        cv.ell([cx - r * .7, cy - r * .7, cx + r * .7, cy + r * .7], fill=col)
    elif kind == "q":
        cv.rr([cx - r * .62, cy - r * .62, cx + r * .62, cy + r * .62], 3, fill=col)
    elif kind == "t":
        cv.poly([(cx, cy - r * .75), (cx + r * .75, cy + r * .6), (cx - r * .75, cy + r * .6)], col)
    else:
        star(cv, cx, cy, r * .8, col, col)


ICON = {
    "up": lambda cv, x, y, s: arrow(cv, x, y, s, 0), "down": lambda cv, x, y, s: arrow(cv, x, y, s, 180),
    "left": lambda cv, x, y, s: turn(cv, x, y, s, False), "right": lambda cv, x, y, s: turn(cv, x, y, s, True),
    "flag": flag, "rep": repeat, "snd": sound, "bulb": bulb, "wag": wag, "spin": spin, "wait": wait,
}
KIND = {"up": "move", "down": "move", "left": "move", "right": "move", "flag": "ctrl", "rep": "ctrl", "wait": "ctrl",
        "snd": "fx", "bulb": "fx", "wag": "move", "spin": "move"}


def tile(cv, x, y, sz, key, badge=None, ghost=False, ring=None, kind=None):
    k = kind or KIND[key]
    col, sh = (C[k], SHADOW[k]) if not ghost else ("#DDE6E1", "#C3CEC8")
    if ring:
        cv.rr([x - 8, y - 8, x + sz + 8, y + sz + 8], sz * .24 + 6, fill=ring)
    cv.rr([x, y + 10, x + sz, y + sz + 10], sz * .22, fill=sh)
    cv.rr([x, y, x + sz, y + sz], sz * .22, fill=col)
    if ghost:
        cv.d.rounded_rectangle([x * S, y * S, (x + sz) * S, (y + sz) * S], int(sz * .22 * S), outline="#9CB0A7", width=4 * S)
        # bong mo cua khoi can dat
        tmp = Cv(8, 8)
    if key == "flag":
        flag(cv, x + sz / 2, y + sz / 2, sz * .5)
    elif ghost:
        # icon xam nhat
        sub = Cv(1, 1)
        ICON[key](_Fade(cv), x + sz / 2, y + sz / 2, sz * .42)
    else:
        ICON[key](cv, x + sz / 2, y + sz / 2, sz * .42)
    if badge:
        shape_badge(cv, x + sz - 26, y + 26, 17, badge, "#16231D" if False else "white", ring=SHADOW[k])


class _Fade:
    """Boc Cv: doi 'white' thanh xam xanh nhat (icon bong mo)."""
    def __init__(self, cv):
        self.cv = cv

    def _c(self, f):
        return "#A9BDB3" if f == "white" else f

    def poly(self, p, fill): self.cv.poly(p, self._c(fill))
    def line(self, p, fill, w): self.cv.line(p, self._c(fill), w)
    def arc(self, b, a0, a1, fill, w): self.cv.arc(b, a0, a1, self._c(fill), w)
    def ell(self, b, fill=None, outline=None, width=0): self.cv.ell(b, self._c(fill) if fill else None, outline, width)
    def rr(self, b, r, fill=None, outline=None, width=0): self.cv.rr(b, r, self._c(fill) if fill else None, outline, width)
    def text(self, xy, t, f, fill=INK, anchor="la"): self.cv.text(xy, t, f, self._c(fill), anchor)


def run_stop(cv, x, y, d=200, lab=False):
    cv.ell([x - 8, y + 12, x + d + 8, y + d + 20], fill=SHADOW["go"])
    cv.ell([x, y, x + d, y + d], fill=C["go"])
    cv.poly([(x + d * .38, y + d * .26), (x + d * .38, y + d * .74), (x + d * .76, y + d * .5)], "white")
    y2 = y + d + 56
    cv.ell([x - 8, y2 + 12, x + d + 8, y2 + d + 20], fill=SHADOW["stop"])
    cv.ell([x, y2, x + d, y2 + d], fill=C["stop"])
    cv.rr([x + d * .3, y2 + d * .3, x + d * .7, y2 + d * .7], 14, fill="white")
    return y2 + d


def jack_icon(cv, x, y, col, kind):
    """O jack RJ12 thu nho (khuyet kheo o tren) + dau hinh cua cong."""
    cv.rr([x, y, x + 64, y + 54], 10, fill=col)
    cv.rr([x + 12, y + 14, x + 52, y + 44], 4, fill="#15171A")
    cv.rr([x + 25, y + 6, x + 39, y + 16], 2, fill="#15171A")
    shape_badge(cv, x + 32, y + 30, 13, kind, "white")


def topbar(cv, dev_img, name, dot="#1F9D57", extra=None):
    cv.rr([0, 0, W, 110], 0, fill="white")
    cv.line([(0, 110), (W, 110)], "#D3DCD8", 2)
    cv.rr([28, 14, 420, 96], 41, fill=MIST)
    cv.paste(dev_img.convert("RGB").resize((78, 56)), (40, 27)) if dev_img else None
    cv.ell([128, 44, 154, 70], fill=dot)
    cv.text((172, 56), name, font("Bold", 30), INK, "lm")
    # wifi
    for i, r in enumerate((14, 26, 38)):
        cv.arc([360 - r, 70 - r, 360 + r, 70 + r], 230, 310, dot, 5)
    cv.ell([356, 66, 364, 74], fill=dot)
    # nut nha / xoa / the
    for i, x in enumerate((1330, 1430, 1530)):
        cv.rr([x, 14, x + 82, 96], 22, fill=MIST)
    cv.poly([(1371, 38), (1349, 58), (1393, 58)], PINE)
    cv.rr([1355, 56, 1387, 82], 3, fill=PINE)
    cv.rr([1458, 40, 1486, 82], 5, fill=PINE)
    cv.rr([1450, 34, 1494, 42], 3, fill=PINE)
    cv.rr([1550, 32, 1594, 80], 6, outline=PINE, width=5)
    cv.line([(1560, 46), (1584, 46)], PINE, 4)
    cv.line([(1560, 58), (1584, 58)], PINE, 4)


def grid(cv, x, y, n=6, cell=92, car=(0, 5), goal=(3, 2), path=()):
    cv.rr([x - 12, y - 12, x + n * cell + 12, y + n * cell + 12], 30, fill="white", outline=PINE, width=7)
    for i in range(n):
        for j in range(n):
            col = "#F5F9F7" if (i + j) % 2 == 0 else "#DCE8E2"
            cv.rr([x + i * cell, y + j * cell, x + (i + 1) * cell, y + (j + 1) * cell], 0, fill=col)
    for (i, j) in path:
        cv.ell([x + (i + .5) * cell - 9, y + (j + .5) * cell - 9, x + (i + .5) * cell + 9, y + (j + .5) * cell + 9], fill="#2F7BE0")
    gx, gy = goal
    cv.rr([x + gx * cell, y + gy * cell, x + (gx + 1) * cell, y + (gy + 1) * cell], 0, fill="#FFF1C4")
    star(cv, x + (gx + .5) * cell, y + (gy + .5) * cell, 34)
    ci, cj = car
    px, py = x + (ci + .5) * cell, y + (cj + .5) * cell
    cv.rr([px - 31, py - 36, px + 31, py + 36], 14, fill="#C8312B")
    cv.rr([px - 24, py - 28, px + 24, py - 4], 8, fill="#25272A")
    cv.ell([px - 17, py - 24, px - 3, py - 8], fill="white")
    cv.ell([px + 3, py - 24, px + 17, py - 8], fill="white")
    cv.ell([px - 12, py - 20, px - 6, py - 12], fill="#25272A")
    cv.ell([px + 6, py - 20, px + 12, py - 12], fill="#25272A")


def strip(cv, x, y, keys, sz=150, gap=16, per_row=4, rows=2, badges=None, active=None, ring=None):
    """Dai lenh dang 2 hang 4 o. keys: danh sach; o dau luon la co Bat dau."""
    cv.rr([x - 18, y - 18, x + per_row * sz + (per_row - 1) * gap + 18, y + rows * sz + (rows - 1) * (gap + 14) + 28], 34,
          fill="white")
    n = 0
    for r in range(rows):
        for c in range(per_row):
            tx, ty = x + c * (sz + gap), y + r * (sz + gap + 14)
            if n < len(keys):
                k = keys[n]
                tile(cv, tx, ty, sz, k if k != "ghost" else "up", badge=(badges or {}).get(n), ring=(ring or {}).get(n))
            else:
                cv.d.rounded_rectangle([tx * S, ty * S, (tx + sz) * S, (ty + sz) * S], int(sz * .22 * S), outline="#B5C4BC",
                                       width=5 * S)
                if n == len(keys):
                    cv.ell([tx + sz / 2 - 20, ty + sz / 2 - 20, tx + sz / 2 + 20, ty + sz / 2 + 20], outline="#B5C4BC", width=5)
                    cv.line([(tx + sz / 2 - 11, ty + sz / 2), (tx + sz / 2 + 11, ty + sz / 2)], "#B5C4BC", 5)
                    cv.line([(tx + sz / 2, ty + sz / 2 - 11), (tx + sz / 2, ty + sz / 2 + 11)], "#B5C4BC", 5)
            n += 1


def palette(cv, y, keys, sz=190, badges=None, kinds=None, tint="#D8E6F3"):
    n = len(keys)
    gap = 28
    tot = n * sz + (n - 1) * gap
    x0 = (W - tot) // 2
    cv.rr([x0 - 34, y - 30, x0 + tot + 34, y + sz + 54], 44, fill=tint)
    for i, k in enumerate(keys):
        tile(cv, x0 + i * (sz + gap), y, sz, k, badge=(badges or {}).get(i))


def hint_card(cv, x, y, w, h, img, label, dot="#1F9D57"):
    cv.rr([x, y, x + w, y + h], 30, fill="white")
    cv.paste(Image.open(img).convert("RGB").crop((150, 80, 1050, 720)), (x + 20, y + 16), (w - 40, int((w - 40) * 640 / 900)))
    cv.ell([x + 24, y + h - 56, x + 52, y + h - 28], fill=dot)
    cv.text((x + 66, y + h - 42), label, font("SemiBold", 26), INK, "lm")


def thumb(path, box=(150, 80, 1050, 720)):
    return Image.open(path).convert("RGB").crop(box)


# -------------------------------------------------------------------- screens --
def car_img():
    p = HERE.parent / "concepts" / "concept-a-3-4.png"
    return thumb(p, (100, 60, 900, 640))


def m1_chooser():
    cv = Cv()
    cv.text((W / 2, 70), "Chọn bạn robot", font("Bold", 52), INK, "mm")
    cards = [("Xe lập trình", HERE.parent / "concepts" / "concept-a-3-4.png", (100, 60, 900, 640), "S3"),
             ("Xe lắp ghép", CON / "model-car.png", (120, 20, 1080, 660), "XA003"),
             ("Cún vẫy đuôi", CON / "model-dog.png", (120, 20, 1080, 660), "XA003"),
             ("Quạt và đèn", CON / "model-fan.png", (120, 20, 1080, 660), "XA003")]
    cw, ch, gap = 372, 640, 28
    x0 = (W - (4 * cw + 3 * gap)) // 2
    for i, (nm, p, box, kind) in enumerate(cards):
        x = x0 + i * (cw + gap)
        y = 170
        sel = i == 2
        cv.rr([x - 8, y - 8 + 10, x + cw + 8, y + ch + 18], 44, fill="#C3CEC8")
        cv.rr([x, y, x + cw, y + ch], 40, fill="white", outline=C["go"] if sel else "#D3DCD8", width=10 if sel else 3)
        cv.paste(thumb(p, box), (x + 24, y + 40), (324, 240))
        cv.text((x + cw / 2, y + 340), nm, font("Bold", 36), INK, "mm")
        dot = "#1F9D57" if i != 3 else "#B5C4BC"
        cv.ell([x + cw / 2 - 98, y + 400, x + cw / 2 - 66, y + 432], fill=dot)
        for k, r in enumerate((14, 26, 38)):
            cv.arc([x + cw / 2 - 20 - r, y + 428 - r, x + cw / 2 - 20 + r, y + 428 + r], 230, 310, dot, 5)
        cv.text((x + cw / 2 + 24, y + 416), "sẵn sàng" if i != 3 else "tắt", font("Regular", 26), INK, "lm")
        # tam the-loai: o cam nao
        icons = {0: ["up", "left", "right"], 1: ["up", "left", "right"], 2: ["wag", "bulb", "rep"], 3: ["spin", "bulb", "rep"]}[i]
        for j, k in enumerate(icons):
            tile(cv, x + 38 + j * 104, y + 480, 88, k)
        if sel:
            cv.ell([x + cw - 70, y - 30, x + cw + 10, y + 50], fill=C["go"])
            check(cv, x + cw - 30, y + 10, 30)
    cv.text((W / 2, 1000), "Chạm hình để chọn · mỗi bé một lượt", font("Regular", 30), "#5B6B63", "mm")
    return cv.save(MOCK / "m1-chon-thiet-bi.png")


def m2_car():
    cv = Cv()
    topbar(cv, car_img(), "Xe đỏ")
    grid(cv, 54, 150, cell=92, path=((0, 4), (0, 3), (1, 3), (2, 3)))
    strip(cv, 662, 150, ["flag", "up", "up", "right", "up", "up"], sz=150)
    hint_card(cv, 662, 560, 666, 124, HERE.parent / "concepts" / "concept-a-3-4.png", "Xe đã nối, sẵn sàng") if False else None
    # trang thai xe that
    cv.rr([662, 570, 1350, 700], 34, fill="white")
    cv.paste(car_img(), (680, 582), (170, 118))
    cv.ell([860, 612, 892, 644], fill=C["go"])
    for r in (14, 26, 38):
        cv.arc([930 - r, 650 - r, 930 + r, 650 + r], 230, 310, C["go"], 5)
    cv.text((908, 628), "Xe thật sẵn sàng", font("SemiBold", 30), INK, "lm") if False else None
    cv.text((1000, 640), "xe thật", font("SemiBold", 30), INK, "lm")
    run_stop(cv, 1402, 150)
    palette(cv, 800, ["up", "down", "left", "right", "rep", "snd", "bulb"], sz=186)
    return cv.save(MOCK / "m2-lap-trinh-xe.png")


def m3_dog():
    cv = Cv()
    topbar(cv, thumb(CON / "model-dog.png", (120, 20, 1080, 660)), "Cún")
    # cung truc: hinh cun that voi ghi chu cong
    cv.rr([42, 138, 640, 740], 36, fill="white", outline=PINE, width=7)
    cv.paste(thumb(CON / "model-dog.png", (120, 20, 1080, 660)), (62, 190), (560, 378))
    # doi chieu tile - o cam tren khoi nao
    cv.rr([70, 600, 614, 716], 28, fill="#F4F7F5")
    for j, (kind, col, lab) in enumerate((("t", C["move"], ""), ("o", C["fx"], ""))):
        pass
    jack_icon(cv, 96, 630, C["move"], "t")
    jack_icon(cv, 190, 630, C["fx"], "s")
    cv.text((280, 657), "ổ cùng màu", font("Regular", 24), INK, "lm")
    cv.text((166, 658), "= cổng xanh dương trên khối thân vàng", font("Regular", 26), INK, "lm") if False else None
    cv.poly([(300, 628), (336, 688), (264, 688)], C["move"]) if False else None
    # duoi: vong cung gat
    cv.arc([60, 160, 220, 320], 200, 340, C["move"], 12)
    strip(cv, 690, 150, ["flag", "wag", "bulb", "wag", "rep"], sz=150, badges={1: "t", 3: "t", 2: "s"})
    cv.rr([690, 570, 1352, 700], 34, fill="white")
    cv.ell([716, 616, 748, 648], fill=C["go"])
    for r in (14, 26, 38):
        cv.arc([800 - r, 650 - r, 800 + r, 650 + r], 230, 310, C["go"], 5)
    cv.text((860, 634), "cún thật", font("SemiBold", 30), INK, "lm")
    run_stop(cv, 1402, 150)
    palette(cv, 800, ["wag", "bulb", "wait", "rep"], sz=200, badges={0: "t", 1: "s"}, tint="#E7EAF3")
    return cv.save(MOCK / "m3-lap-trinh-cun.png")


def m4_challenge():
    cv = Cv()
    topbar(cv, thumb(CON / "model-dog.png", (120, 20, 1080, 660)), "Cún")
    # the thu thach
    cv.rr([42, 138, 1598, 470], 40, fill="#FFF7DC", outline=C["ctrl"], width=8)
    star(cv, 100, 196, 36)
    cv.paste(thumb(CON / "model-dog.png", (120, 20, 1080, 660)), (130, 180), (390, 263))
    arrow(cv, 560, 296, 52, 90, "#B98512")
    cv.text((560, 396), "làm giống", font("Bold", 30), "#8A6410", "mm") if False else None
    for i, k in enumerate(["flag", "wag", "bulb", "wag"]):
        tile(cv, 660 + i * 170, 210, 150, k, badge={1: "t", 2: "s", 3: "t"}.get(i))
    cv.ell([1420, 200, 1590, 370], fill="white") if False else None
    # dai cua be: 2 dung, 1 goi y, 1 trong
    strip(cv, 160, 590, ["flag", "wag"], sz=170, per_row=4, rows=1, ring={0: "#BDEBCB", 1: "#BDEBCB"}, badges={1: "t"})
    for j in range(2, 4):
        x = 160 + j * (170 + 16)
        tile(cv, x, 590, 170, ["bulb", "wag"][j - 2], ghost=True, badge=["s", "t"][j - 2])
    for j in (0, 1):
        x = 160 + j * 186
        cv.ell([x + 118, 580, x + 170, 632], fill=C["go"])
        check(cv, x + 144, 607, 22)
    run_stop(cv, 1402, 520, d=170)
    # mau: 4 khoi cho tre chon (thu gon)
    palette(cv, 880, ["wag", "bulb", "wait", "rep"], sz=190, badges={0: "t", 1: "s"}, tint="#E7EAF3")
    for i in range(3):
        star(cv, 1380 + i * 66, 196, 30, "#F2B320" if i < 1 else "#E3E8E5", "#B98512" if i < 1 else "#C3CEC8")
    return cv.save(MOCK / "m4-lam-theo-hinh.png")


def the_giay():
    cv = Cv(1640, 560, "white")
    cv.text((26, 30), "Thẻ hình giấy – cả nhóm xếp trước, một bé nhập vào iPad", font("Bold", 34), INK)
    for n in range(3):
        x = 40 + n * 530
        cv.rr([x, 110, x + 500, 520], 28, fill="#FFF7DC", outline=C["ctrl"], width=6)
        star(cv, x + 50, 156, 24)
        for s in range(n + 1):
            star(cv, x + 440 - s * 36, 156, 14)
        p = [CON / "model-car.png", CON / "model-dog.png", CON / "model-fan.png"][n]
        cv.paste(thumb(p, (120, 20, 1080, 660)), (x + 24, 190), (220, 180))
        ks = [["flag", "up", "right", "up"], ["flag", "wag", "bulb", "wag"], ["flag", "spin", "bulb", "wait"]][n]
        for i, k in enumerate(ks):
            tile(cv, x + 260 + (i % 2) * 112, 190 + (i // 2) * 112, 96, k)
        for i, k in enumerate(ks):
            cv.rr([x + 24 + i * 112, 410, x + 24 + i * 112 + 96, 506], 18, outline="#B5C4BC", width=4)
    return cv.save(MOCK / "m5-the-giay.png")


def sheet():
    ims = [("1 · Chọn thiết bị bằng hình", m1_chooser()), ("2 · Lập trình xe S3 (dải 8 ô, chạm để thêm)", m2_car()),
           ("3 · Lập trình cún (dấu cổng = ổ cắm)", m3_dog()), ("4 · Làm theo hình (thẻ thử thách, ô bóng mờ)", m4_challenge())]
    models = [("Xe lắp ghép (jack RJ12 mặt sau)", CON / "model-car.png"), ("Lõi trong khối (xray, hộp ước lượng)", CON / "model-car-xray.png"),
              ("Cún vẫy đuôi", CON / "model-dog.png"), ("Quạt + đèn", CON / "model-fan.png"),
              ("Bộ não UNO (phương án rẻ)", CON / "model-uno.png"), ("Gạch LEGO nhỏ vs khối điện tử", CON / "model-parts.png")]
    Wd = 1200
    f = lambda w, s: ImageFont.truetype(str(FONTS / ("BeVietnamPro-%s.ttf" % w)), s)
    tiles = []
    tiles.append(("Mô hình lắp ghép (stud 16 mm; vàng = bộ não, xanh dương = chuyển động, tím = đèn)", None))
    rows = []
    th = 270
    # hang 1: 3 mo hinh, hang 2: xray + gauge + the giay thumb
    def row(items, h):
        n = len(items)
        w = (Wd - 20 * (n + 1)) // n
        pics = []
        for t, p in items:
            a = Image.open(p).convert("RGB") if not isinstance(p, Image.Image) else p.convert("RGB")
            a = a.resize((w, int(w * a.height / a.width)))
            pics.append((t, a.crop((0, 0, w, min(a.height, h)))))
        hh = max(a.height for _, a in pics)
        im = Image.new("RGB", (Wd, hh + 46), MIST)
        d = ImageDraw.Draw(im)
        for i, (t, a) in enumerate(pics):
            im.paste(a, (20 + i * (w + 20), 0))
            d.text((20 + i * (w + 20) + 6, a.height + 8), t, font=f("SemiBold", 20), fill=INK)
        return im
    blocks = []
    hd = lambda t, c=INK: _head(t, Wd)
    blocks.append(hd("Bước 0 mẫu giáo vòng 2 – tương thích LEGO + jack RJ12 + app iPad (5–6 tuổi)"))
    blocks.append(row([(m[0], m[1]) for m in models[:3]], 280))
    blocks.append(row([(m[0], m[1]) for m in models[3:]], 280))
    blocks.append(row([("Thẻ giấy cho nhóm", HERE / "mockups" / "m5-the-giay.png")], 420))
    blocks.append(hd("App iPad ngang (1640 × 1140 ~ 4:3)"))
    blocks.append(row([ims[0], ims[1]], 420))
    blocks.append(row([ims[2], ims[3]], 420))
    H_ = sum(b.height for b in blocks)
    out = Image.new("RGB", (Wd, H_), MIST)
    y = 0
    for b in blocks:
        out.paste(b, (0, y))
        y += b.height
    out.save(HERE / "contact-sheet.png")
    print("OK", out.size)


def _head(t, Wd):
    im = Image.new("RGB", (Wd, 66), MIST)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, Wd, 6], fill=PINE)
    d.text((20, 18), t, font=ImageFont.truetype(str(FONTS / "BeVietnamPro-Bold.ttf"), 28), fill=INK)
    return im


if __name__ == "__main__":
    MOCK.mkdir(exist_ok=True)
    the_giay()
    sheet()
