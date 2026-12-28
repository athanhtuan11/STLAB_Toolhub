"""Ve so do dau 220 V cho 4 relay (bom/contactor, van len bon, van tuoi, den) -> docs/img/wiring-220v.png.

Chay: python docs/draw_220v_wiring.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent / "img" / "wiring-220v.png"
C_L = "#c53030"   # day pha L
C_N = "#2b6cb0"   # day trung tinh N
C_PE = "#2f855a"  # day tiep dia PE
C_LV = "#555"     # tin hieu 3,3/5 V
LW = 2.6


def line(ax, pts, c, lw=LW, ls="-"):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, ls=ls, solid_capstyle="round", zorder=2)


def dot(ax, x, y, c):
    ax.plot(x, y, "o", color=c, ms=7, zorder=4)


def box(ax, x, y, w, h, title, fc, ec="#222", fs=12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.08", fc=fc, ec=ec, lw=2, zorder=1))
    ax.text(x + w / 2, y + h - 0.25, title, ha="center", va="top", fontsize=fs, fontweight="bold", zorder=5)


def relay(ax, x, y, name, gpio):
    """Khoi relay: o vit COM (tren trai), NO (tren phai). Tra ve toa do COM, NO."""
    box(ax, x, y, 2.6, 1.9, "", "#ebf8ff", fs=11)
    ax.text(x + 1.3, y + 1.05, f"Relay {name}", ha="center", va="center", fontsize=10.5, fontweight="bold", zorder=5)
    ax.text(x + 1.3, y + 0.6, f"IN ← {gpio} (jumper H)", ha="center", va="center", fontsize=9, color=C_LV, zorder=5)
    com = (x + 0.55, y + 1.9)
    no = (x + 2.05, y + 1.9)
    for (px, py), t in ((com, "COM"), (no, "NO")):
        ax.plot(px, py, "s", color="#222", ms=8, zorder=5)
        ax.text(px + (-0.12 if t == "COM" else 0.12), py + 0.12, t, ha="right" if t == "COM" else "left", va="bottom",
                fontsize=9.5, fontweight="bold", zorder=5)
    ax.text(x + 1.3, y + 0.15, "NC: bỏ trống", ha="center", va="bottom", fontsize=8.5, color="#718096")
    return com, no


def main():
    fig, ax = plt.subplots(figsize=(16, 10), dpi=120)
    ax.set_xlim(-1, 25)
    ax.set_ylim(-3.2, 13.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(12, 12.8, "pump-control – Đấu 220 VAC cho 4 relay (fw 1.5.0)", ha="center", fontsize=17, fontweight="bold")

    # Thanh cai L / N / PE
    yL, yN, yPE = 11.2, 0.6, -0.4
    line(ax, [(0.2, yL), (24.2, yL)], C_L, lw=3.5)
    line(ax, [(0.2, yN), (24.2, yN)], C_N, lw=3.5)
    line(ax, [(0.2, yPE), (24.2, yPE)], C_PE, lw=3.5)
    ax.text(0.0, yL, "L", ha="right", va="center", fontsize=15, fontweight="bold", color=C_L)
    ax.text(0.0, yN, "N", ha="right", va="center", fontsize=15, fontweight="bold", color=C_N)
    ax.text(0.0, yPE, "PE", ha="right", va="center", fontsize=13, fontweight="bold", color=C_PE)
    ax.text(0.3, yL + 0.35, "từ aptomat / RCD tủ nhà", fontsize=10, color=C_L)

    cols = [
        ("BƠM", "GPIO26", 1.0),
        ("VAN LÊN BỒN", "GPIO33", 7.0),
        ("VAN TƯỚI", "GPIO32", 13.0),
        ("ĐÈN", "GPIO27", 19.0),
    ]
    ry = 5.6
    for name, gpio, x in cols:
        com, no = relay(ax, x, ry, name, gpio)
        # L -> COM
        if name == "BƠM":
            # qua cong tac xoay TAT / TU DONG
            sx, sy = com[0], 9.4
            line(ax, [(sx, yL), (sx, sy + 0.45)], C_L)
            ax.add_patch(FancyBboxPatch((sx - 0.9, sy - 0.55), 1.8, 1.0, boxstyle="round,pad=0.05", fc="#fffaf0",
                                        ec="#b7791f", lw=2, zorder=3))
            ax.text(sx, sy - 0.05, "Công tắc\nTẮT / TỰ ĐỘNG", ha="center", va="center", fontsize=8.5, zorder=6)
            line(ax, [(sx, sy - 0.55), com], C_L)
            ax.text(sx + 1.0, 8.4, "TỰ ĐỘNG", fontsize=8.5, color="#b7791f")
        else:
            line(ax, [(com[0], yL), com], C_L)
        dot(ax, com[0], yL, C_L)
        # NO -> tai
        tx, ty, tw, th = x + 0.2, 2.0, 2.6, 1.9
        if name == "BƠM":
            box(ax, tx, ty, tw, th, "Contactor\nLS MC-22b", "#fefcbf", fs=10.5)
            ax.text(tx + 0.5, ty + th + 0.05, "A1", ha="center", va="bottom", fontsize=10, fontweight="bold")
            ax.text(tx + 0.5, ty - 0.05, "A2", ha="center", va="top", fontsize=10, fontweight="bold")
            ax.text(tx + tw / 2, ty + 0.45, "cuộn hút 220 VAC\n(TODO đọc nhãn)", ha="center", fontsize=8, color="#744210")
            line(ax, [no, (no[0], 4.6), (tx + 0.5, 4.6), (tx + 0.5, ty + th)], C_L)
            line(ax, [(tx + 0.5, ty), (tx + 0.5, yN)], C_N)
            dot(ax, tx + 0.5, yN, C_N)
        else:
            label = {"VAN LÊN BỒN": "Van UW-25 #1\nthường đóng",
                     "VAN TƯỚI": "Van UW-25 #2\nthường đóng",
                     "ĐÈN": "Đèn trụ\n+ đèn hắt\n(song song)"}[name]
            box(ax, tx, ty, tw, th, label, "#f0fff4" if name != "ĐÈN" else "#fffff0", fs=10)
            line(ax, [no, (no[0], 4.6), (tx + 0.5, 4.6), (tx + 0.5, ty + th)], C_L)
            line(ax, [(tx + 0.5, ty), (tx + 0.5, yN)], C_N)
            dot(ax, tx + 0.5, yN, C_N)
            if name == "ĐÈN":
                line(ax, [(tx + 2.1, ty), (tx + 2.1, yPE)], C_PE)
                dot(ax, tx + 2.1, yPE, C_PE)
                ax.text(tx + 2.25, 1.3, "PE (trụ kim loại)", fontsize=8, color=C_PE, rotation=90, va="center")

    # Motor qua tiep diem chinh contactor
    ax.text(4.0, 3.0, "Tiếp điểm chính contactor\nđóng L + N → motor 2 HP\n(dây 2,5 mm²) – PE nối motor + tủ",
            fontsize=9, va="center", color="#744210")

    ax.text(-0.8, -1.3,
            "Dây: L đỏ/nâu, N xanh, PE vàng-xanh. Dây van/đèn/cuộn hút ≥ 1 mm²; motor 2,5 mm².  "
            "Chỉ dùng cặp COM–NO (relay nghỉ = hở = tắt). NC bỏ trống.",
            fontsize=10.5, va="top")
    ax.text(-0.8, -2.0,
            "Relay chỉ cắt dây L, N đi thẳng.  ESP32 + module relay (5 V) ở NGĂN ĐIỆN ÁP THẤP; dây 220 V chỉ chạm cầu vít "
            "COM/NO, không đi qua mặt bo ESP32.",
            fontsize=10.5, va="top")
    ax.text(-0.8, -2.7,
            "⚠ CẮT APTOMAT + thử bút trước khi đấu.  Đo thông mạch COM–NO trên từng relay trước (mất điện: COM–NO hở).  "
            "Bấm TEST RCD sau khi lắp.",
            fontsize=11, va="top", color="#c53030", fontweight="bold")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(OUT.resolve())


if __name__ == "__main__":
    main()
