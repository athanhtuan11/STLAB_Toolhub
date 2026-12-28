"""Ve so do dau phao JY-121 vao ESP32 (3,3 V, khong cach ly) -> docs/img/float-wiring.png.

Chay: python docs/draw_float_wiring.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

OUT = Path(__file__).parent / "img" / "float-wiring.png"
LW = 2.2
C_WIRE = "#222"
C_GND = "#2b6cb0"
C_33 = "#c53030"


def line(ax, pts, color=C_WIRE, ls="-", lw=LW):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, ls=ls, lw=lw, solid_capstyle="round", zorder=2)


def dot(ax, x, y):
    ax.plot(x, y, "o", color=C_WIRE, ms=7, zorder=3)


def resistor(ax, x0, y0, x1, y1, label, color=C_WIRE):
    """Dien tro dang hop chu nhat (IEC) giua 2 diem thang hang."""
    vertical = x0 == x1
    L = abs((y1 - y0) if vertical else (x1 - x0))
    body = 1.1
    lead = (L - body) / 2
    if vertical:
        s = 1 if y1 > y0 else -1
        line(ax, [(x0, y0), (x0, y0 + s * lead)], color)
        line(ax, [(x0, y1 - s * lead), (x0, y1)], color)
        yb = min(y0 + s * lead, y1 - s * lead)
        ax.add_patch(Rectangle((x0 - 0.22, yb), 0.44, body, fill=True, fc="white", ec=C_WIRE, lw=LW, zorder=3))
        ax.text(x0 - 0.4, yb + body / 2, label, ha="right", va="center", fontsize=13, fontweight="bold")
    else:
        s = 1 if x1 > x0 else -1
        line(ax, [(x0, y0), (x0 + s * lead, y0)], color)
        line(ax, [(x1 - s * lead, y0), (x1, y0)], color)
        xb = min(x0 + s * lead, x1 - s * lead)
        ax.add_patch(Rectangle((xb, y0 - 0.22), body, 0.44, fill=True, fc="white", ec=C_WIRE, lw=LW, zorder=3))
        ax.text(xb + body / 2, y0 + 0.45, label, ha="center", va="bottom", fontsize=13, fontweight="bold")


def capacitor(ax, x, y_top, y_bot, label):
    mid = (y_top + y_bot) / 2
    line(ax, [(x, y_top), (x, mid + 0.12)])
    line(ax, [(x, mid - 0.12), (x, y_bot)], C_GND)
    for yy in (mid + 0.12, mid - 0.12):
        line(ax, [(x - 0.4, yy), (x + 0.4, yy)], lw=3)
    ax.text(x - 0.55, mid, label, ha="right", va="center", fontsize=13, fontweight="bold")


def main():
    fig, ax = plt.subplots(figsize=(14, 8.2), dpi=130)
    ax.set_xlim(-6.2, 13.2)
    ax.set_ylim(-2.6, 8.6)
    ax.set_aspect("equal")
    ax.axis("off")

    ax.text(3.5, 8.25, "pump-control – Đấu phao JY-121 vào ESP32 (3,3 V, không cách ly) – linh kiện có sẵn: 2 kΩ + 47 µF",
            ha="center", va="center", fontsize=16, fontweight="bold")

    # --- Ngan dien ap thap trong tu ---
    ax.add_patch(FancyBboxPatch((0.6, -0.3), 12.2, 7.9, boxstyle="round,pad=0.1", fc="#f7fafc",
                                ec="#718096", lw=1.5, ls="--", zorder=0))
    ax.text(0.8, 7.35, "TRONG TỦ – ngăn điện áp thấp (cùng ESP32)", fontsize=11, color="#4a5568", va="top")

    # --- ESP32 ---
    ax.add_patch(FancyBboxPatch((9.6, 0.3), 2.8, 6.2, boxstyle="round,pad=0.1", fc="#edf2f7", ec=C_WIRE, lw=LW, zorder=1))
    ax.text(11.0, 6.05, "ESP32\nDevKitC", ha="center", va="top", fontsize=13, fontweight="bold")
    pins = {"3V3": 5.6 - 0.6, "GPIO32": 3.0, "GND": 0.8}
    for name, y in pins.items():
        ax.plot(9.6, y, "s", color=C_WIRE, ms=7, zorder=3)
        ax.text(9.8, y, name, ha="left", va="center", fontsize=12, fontweight="bold",
                color={"3V3": C_33, "GND": C_GND}.get(name, C_WIRE))

    y33, ysig, ygnd = pins["3V3"], pins["GPIO32"], pins["GND"]
    xN = 2.6      # nut sau dien tro keo len
    xG = 7.6      # nut chan GPIO (tu)

    # 3V3 -> R keo len 470 -> nut N
    line(ax, [(9.6, y33), (xN, y33)], C_33)
    resistor(ax, xN, y33, xN, ysig, "2 × 2 kΩ\nsong song\n(= 1 kΩ, kéo lên)")
    dot(ax, xN, ysig)
    # N -> R noi tiep 1k -> nut G -> GPIO32
    resistor(ax, xN, ysig, xG, ysig, "2 kΩ (nối tiếp)")
    dot(ax, xG, ysig)
    line(ax, [(xG, ysig), (9.6, ysig)])
    # tu 100 nF G -> GND
    capacitor(ax, xG, ysig, ygnd, "47 µF hóa\n(+ phía GPIO,\n− về GND)")
    dot(ax, xG, ygnd)
    # ray GND
    line(ax, [(-1.0, ygnd), (9.6, ygnd)], C_GND)

    # --- Cap 12 m ---
    line(ax, [(xN, ysig), (0.6, ysig)])
    line(ax, [(0.6, ysig), (-1.0, ysig)], ls=(0, (4, 3)))
    line(ax, [(0.6, ygnd), (-1.0, ygnd)], C_GND, ls=(0, (4, 3)))
    ax.text(-0.2, (ysig + ygnd) / 2, "cáp 2 lõi xoắn\n≈ 12 m\n(không đi chung\ncáp motor/220 V)",
            ha="center", va="center", fontsize=10.5, color="#4a5568")

    # --- Phao ---
    ax.add_patch(FancyBboxPatch((-5.9, -0.2), 4.4, 5.0, boxstyle="round,pad=0.1", fc="#fffaf0", ec="#b7791f", lw=LW, zorder=1))
    ax.text(-3.7, 4.55, "Phao JY-121\n(trên bồn chứa)", ha="center", va="top", fontsize=13, fontweight="bold")
    xa = -2.0
    line(ax, [(-1.0, ysig), (xa, ysig)])
    line(ax, [(-1.0, ygnd), (xa, ygnd)], C_GND)
    ax.plot(xa, ysig, "o", mfc="white", mec=C_WIRE, ms=10, zorder=4)
    ax.plot(xa, ygnd, "o", mfc="white", mec=C_WIRE, ms=10, zorder=4)
    ax.text(xa - 0.3, ysig, "A1", ha="right", va="center", fontsize=13, fontweight="bold")
    ax.text(xa - 0.3, ygnd, "A2", ha="right", va="center", fontsize=13, fontweight="bold")
    # tiep diem (ve dang ho)
    line(ax, [(xa, ysig), (xa, ysig - 0.6)])
    line(ax, [(xa, ygnd), (xa, ygnd + 0.6)])
    line(ax, [(xa, ygnd + 0.6), (xa - 0.55, ysig - 0.75)])
    ax.text(-4.1, 1.85, "cạn → ĐÓNG\nđầy → HỞ", ha="center", va="center", fontsize=11.5)
    ax.text(-3.7, 0.15, "B1, B2: bỏ trống", ha="center", va="center", fontsize=10.5, color="#4a5568")

    # --- Bang logic + canh bao ---
    ax.text(-5.9, -1.0,
            "Cạn: A1–A2 đóng → GPIO32 = LOW → mở van 1 + bơm lên bồn.     "
            "Đầy hoặc ĐỨT DÂY: GPIO32 = HIGH → dừng (an toàn).\n"
            "Dòng qua tiếp điểm ≈ 3,3 V / 1 kΩ ≈ 3,3 mA.  Firmware lọc: giữ nguyên ≈ 5 s mới tính.  "
            "\"Chạy tối đa\" chặn bơm mãi nếu phao kẹt.",
            fontsize=10.5, va="top")
    ax.text(-5.9, -2.05,
            "⚠ KHÔNG cấp 220 V vào A1/A2/B1/B2.  Cắt aptomat khi đấu.  Trước khi đấu: đo A1–A2 "
            "(thả phao = thông, kéo lên = hở).",
            fontsize=11, va="top", color="#c53030", fontweight="bold")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(OUT.resolve())


if __name__ == "__main__":
    main()
