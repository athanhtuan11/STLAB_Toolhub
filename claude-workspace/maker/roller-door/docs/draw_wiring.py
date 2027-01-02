"""So do dau day cua cuon: ESP32 + 3 relay = bo nut thu hai, theo "Double button switch" tren tem motor -> docs/img/wiring.png

Nut tuong giu nguyen, chi THAO day Y khoi nut tuong; cho vua thao goi la X. Truoc khi ve: kiem mach moi to hop.
Chay: python docs/draw_wiring.py
"""
from itertools import product
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent / "img" / "wiring.png"
# (relay, GPIO, COM, chan dung, day o chan do)
RELAYS = [("LÊN", 26, "W", "NO", "Y"), ("DỪNG", 33, "Y", "NC", "X"), ("XUỐNG", 32, "X", "NO", "G")]
WALL = [("LÊN", "W", "X", False), ("DỪNG", "X", "R", True), ("XUỐNG", "R", "G", False)]  # True = thuong dong


def joined(a, b, relay, wall):
    """Hai day a, b co thong mach khong. relay / wall: nut nao dang nhan."""
    edges = [(c, t) for n, _, c, k, t in RELAYS if (n in relay) == (k == "NO")]
    edges += [(p, q) for n, p, q, nc in WALL if (n in wall) != nc]
    seen = {a}
    for _ in range(6):
        for p, q in edges:
            if p in seen or q in seen:
                seen |= {p, q}
    return b in seen


def check():
    names = ("LÊN", "DỪNG", "XUỐNG")
    for r, w in product([()] + [(n,) for n in names], repeat=2):
        pressed = r + w
        if "DỪNG" in pressed:
            assert "LÊN" in pressed or "XUỐNG" in pressed or not joined("Y", "R", r, w), (r, w)
            continue
        assert joined("Y", "R", r, w), (r, w)
        assert joined("W", "Y", r, w) == ("LÊN" in pressed), (r, w)
        assert joined("R", "G", r, w) == ("XUỐNG" in pressed), (r, w)
    print("kiem 16 to hop: PASS")


COL = {"W": "#8a94a3", "Y": "#d9a400", "X": "#7b3fe4", "G": "#1f9d55", "R": "#d92d20"}
BUS = {"W": 15.5, "Y": 17.0, "X": 18.5, "G": 20.0, "R": 21.5}
V5, GND, SIG = "#d53f8c", "#111111", "#2563eb"


def main():
    check()
    plt.rcParams["font.family"] = "Segoe UI"
    fig, ax = plt.subplots(figsize=(18, 12.5), dpi=110)
    ax.set_xlim(-0.5, 30.5); ax.set_ylim(-3.4, 19.6); ax.axis("off")

    def box(x, y, w, h, fc, ec="#333"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=.25", fc=fc, ec=ec, lw=1.8))

    def wire(pts, c, lw=3):
        ax.plot(*zip(*pts), color=c, lw=lw, solid_capstyle="round", zorder=2)

    def dot(x, y, c):
        ax.plot(x, y, "o", color=c, ms=10, zorder=4)

    def term(x, y):
        ax.plot(x, y, "o", mfc="white", mec="#222", ms=10, mew=2, zorder=5)

    def text(x, y, s, size=13, **k):
        ax.text(x, y, s, fontsize=size, va=k.pop("va", "center"), ha=k.pop("ha", "center"), zorder=6, **k)

    def contact(x, y1, y2, closed):  # tiep diem dung giua 2 cuc
        gap = .45
        m = (y1 + y2) / 2
        wire([(x, y1), (x, m + gap)], "#222", 2); wire([(x, y2), (x, m - gap)], "#222", 2)
        wire([(x, m - gap), (x if closed else x + .6, m + gap)], "#222", 3)

    text(15, 19.1, "Cửa cuốn – ESP32 + 3 relay làm bộ nút thứ hai", 21, fontweight="bold")
    box(5.1, -0.6, 8.1, 16.6, "#f5f8ff", "#c7d5f5")
    text(9.1, 16.5, "3 module relay 5 V (jumper H)", 13, fontweight="bold")

    # ESP32 + nguon
    box(-0.2, 2.2, 3.6, 13.3, "#e8f0fe"); text(1.3, 14.8, "ESP32", 16, fontweight="bold")
    box(-0.2, -2.6, 3.6, 3.2, "#fff1f6"); text(1.2, -1.0, "Nguồn 5 V\n(riêng)", 13, fontweight="bold")
    for y, c, t, yp in ((4.1, V5, "5V", 0.0), (3.3, GND, "GND", -2.0)):
        text(3.1, y, t, 12, ha="right"); term(3.4, y)
        text(3.1, yp, "+" if t == "5V" else "–", 16, ha="right"); term(3.4, yp)
    wire([(3.4, 0.0), (4.2, 0.0), (4.2, 14.1)], V5); wire([(3.4, 4.1), (4.2, 4.1)], V5)
    wire([(3.4, -2.0), (4.7, -2.0), (4.7, 13.3)], GND); wire([(3.4, 3.3), (4.7, 3.3)], GND)

    # Relay
    for i, (name, gpio, com, kind, to) in enumerate(RELAYS):
        y = 11.4 - 5.0 * i
        box(5.6, y, 7.2, 3.7, "white")
        text(8.3, y + 2.4, f"Relay\n{name}", 15, fontweight="bold")
        for dy, c, t, xs in ((2.7, V5, "DC+", 4.2), (1.9, GND, "DC–", 4.7), (1.1, SIG, "IN", 3.4)):
            wire([(xs, y + dy), (5.6, y + dy)], c); term(5.6, y + dy); text(5.9, y + dy, t, 11, ha="left")
            if xs != 3.4 and i:
                dot(xs, y + dy, c)
        term(3.4, y + 1.1); text(3.1, y + 1.1, f"GPIO{gpio}", 12, ha="right")
        # cuc ra: NO tren, COM giua, NC duoi
        ty = {"NO": y + 3.1, "COM": y + 1.85, "NC": y + .6}
        for t, yy in ty.items():
            term(12.8, yy); text(12.45, yy, t, 12, ha="right", fontweight="bold" if t in ("COM", kind) else "normal",
                                 color="#111" if t in ("COM", kind) else "#aaa")
        for t, n in (("COM", com), (kind, to)):
            wire([(12.8, ty[t]), (BUS[n], ty[t])], COL[n]); dot(BUS[n], ty[t], COL[n])
            text(13.9, ty[t] + .3, n, 13, color=COL[n], fontweight="bold")
        text(13.25, ty["NC" if kind == "NO" else "NO"], "để trống", 10, ha="left", color="#999")

    # Motor
    box(14.5, 16.6, 8.0, 1.8, "#e5e7eb"); text(18.5, 18.0, "MOTOR – 4 dây nút bấm", 14, fontweight="bold")
    wall_y = {"W": 13.25, "X": 10.3, "R": 5.6, "G": 2.4}
    low = {"W": 13.25, "Y": 8.25, "X": 3.25, "G": 2.4, "R": 5.6}
    for n, x in BUS.items():
        top = 16.6 if n != "X" else wall_y["X"]
        wire([(x, top), (x, low[n])], COL[n], 4)
        if n != "X":
            term(x, 16.6); text(x, 17.1, n, 15, fontweight="bold")
    # Nut tuong
    box(24.0, 0.9, 6.0, 14.2, "#fffdf3"); text(27.0, 14.5, "Nút tường có sẵn", 14, fontweight="bold")
    for n, yy in wall_y.items():
        wire([(BUS[n], yy), (24.9, yy)], COL[n]); dot(BUS[n], yy, COL[n]); term(24.9, yy)
        text(23.0, yy + .32, n, 13, color=COL[n], fontweight="bold")
    for name, p, q, nc in WALL:
        contact(24.9, wall_y[p], wall_y[q], nc)
        text(26.1, (wall_y[p] + wall_y[q]) / 2, f"{name}\n({'thường đóng' if nc else 'thường hở'})", 12.5, ha="left")
    text(25.3, 10.3, "← tháo dây Y khỏi cực này,\n    nối dây X vào", 11, ha="left", color=COL["X"], fontweight="bold")

    text(14.6, -0.1, "●  có chấm = nối với nhau;  hai dây cắt nhau không có chấm = KHÔNG nối", 12, ha="left")
    text(14.6, -0.9, "X = dây mới, từ chân NC của relay DỪNG tới cực nút tường vừa tháo dây Y", 12, ha="left", color=COL["X"])
    text(14.6, -1.55, "Thứ tự NO / COM / NC trên module có thể khác hình: đấu theo CHỮ IN trên module", 12, ha="left")
    text(14.6, -2.75, "NGUY HIỂM: W Y X G R có thể là 220 V. Cắt CB, đo không điện rồi mới chạm.\n"
         "Không nối dây nào của motor vào ESP32. Vẽ theo tem motor, CHƯA đo thật.", 12.5, ha="left",
         color="#b42318", fontweight="bold")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white"); print(OUT)


if __name__ == "__main__":
    main()
