"""Ve so do dau 220 V cho 4 relay + KP36 + motor -> docs/img/wiring-220v.png.

Chan GPIO theo firmware/main/pump.h (fw 1.5.0). Chay: python docs/draw_220v_wiring.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).parent / "img" / "wiring-220v.png"
C_L, C_N, C_PE, C_LV = "#c53030", "#2b6cb0", "#2f855a", "#4a5568"
Y_L, Y_N, Y_PE = 14.0, 1.6, 0.6


def line(ax, pts, c, lw=2.6):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, solid_capstyle="round", zorder=2)


def dot(ax, x, y, c):
    ax.plot(x, y, "o", color=c, ms=7, zorder=4)


def box(ax, xc, y, w, h, text, fc, ec="#222", fs=10.5):
    ax.add_patch(FancyBboxPatch((xc - w / 2, y), w, h, boxstyle="round,pad=0.06", fc=fc, ec=ec, lw=2, zorder=3))
    ax.text(xc, y + h / 2, text, ha="center", va="center", fontsize=fs, fontweight="bold", zorder=5)


def pin(ax, x, y, text, below=False):
    ax.plot(x, y, "s", color="#222", ms=7, zorder=6)
    ax.text(x + 0.2, y + (-0.12 if below else 0.12), text, ha="left", va="top" if below else "bottom",
            fontsize=10, fontweight="bold", zorder=6)


def part(ax, x, y, w, h, text, fc, top, bottom, **kw):
    box(ax, x, y, w, h, text, fc, **kw)
    pin(ax, x, y + h, top)
    pin(ax, x, y, bottom, below=True)


def main():
    fig, ax = plt.subplots(figsize=(17, 12), dpi=120)
    ax.set_xlim(-1, 25)
    ax.set_ylim(-3.6, 16)
    ax.axis("off")
    ax.text(12, 15.5, "pump-control – đấu relay ra thiết bị 220 VAC (fw 1.5.0, có KP36)", ha="center", fontsize=17,
            fontweight="bold")
    for y, c, t in ((Y_L, C_L, "L"), (Y_N, C_N, "N"), (Y_PE, C_PE, "PE")):
        line(ax, [(0.2, y), (24.4, y)], c, lw=3.6)
        ax.text(0, y, t, ha="right", va="center", fontsize=15, fontweight="bold", color=c)
    ax.text(0.3, Y_L + 0.25, "từ aptomat + RCD tủ nhà", fontsize=10, color=C_L)

    # Cot 1: L -> cong tac -> relay bom -> KP36 -> A1 cuon contactor A2 -> N
    x = 2.4
    line(ax, [(x, Y_L), (x, Y_N)], C_L)
    line(ax, [(x, 2.7), (x, Y_N)], C_N)
    dot(ax, x, Y_L, C_L)
    dot(ax, x, Y_N, C_N)
    part(ax, x, 11.8, 3.2, 1.0, "Công tắc\nTẮT / TỰ ĐỘNG", "#fffaf0", "vào", "ra", ec="#b7791f")
    part(ax, x, 8.8, 3.2, 1.4, "Relay BƠM\nIN ← GPIO26", "#ebf8ff", "COM", "NO")
    part(ax, x, 5.8, 3.2, 1.4, "KP36\náp cao thì HỞ", "#fed7d7", "1", "2 (đo lại)", ec="#c53030")
    part(ax, x, 2.8, 3.2, 1.4, "Cuộn hút\ncontactor MC-22b", "#fefcbf", "A1", "A2")

    # Cot motor: tiep diem chinh contactor
    for xl, c, top, bot in ((6.4, C_L, "1/L1", "2/T1"), (8.6, C_N, "3/L2", "4/T2")):
        pin(ax, xl, 10.2, top)
        pin(ax, xl, 8.8, bot, below=True)
        line(ax, [(xl, 8.8), (xl, 6.2)], c, lw=4)
    line(ax, [(6.4, Y_L), (6.4, 10.2)], C_L, lw=4)
    dot(ax, 6.4, Y_L, C_L)
    line(ax, [(8.6, 10.2), (8.6, 11.3), (10.4, 11.3), (10.4, Y_N)], C_N, lw=4)
    dot(ax, 10.4, Y_N, C_N)
    box(ax, 7.5, 8.8, 3.4, 1.4, "Tiếp điểm chính\ncontactor MC-22b", "#fefcbf")
    box(ax, 7.5, 4.6, 3.4, 1.6, "MOTOR BƠM\n2 HP", "#e9d8fd")
    line(ax, [(7.5, 4.6), (7.5, Y_PE)], C_PE)
    dot(ax, 7.5, Y_PE, C_PE)
    ax.text(7.5, 12.2, "dây 2,5 mm²", ha="center", fontsize=10, color="#744210")

    # 3 cot con lai: L -> COM, NO -> tai -> N
    for x, name, gpio, load, fc in (
        (13.4, "VAN BỒN", "GPIO33", "Van UW-25 #1\nLÊN BỒN", "#f0fff4"),
        (17.8, "VAN TƯỚI", "GPIO32", "Van UW-25 #2\nTƯỚI VƯỜN", "#f0fff4"),
        (22.2, "ĐÈN", "GPIO27", "Đèn trụ + đèn hắt\n(song song)", "#fffff0"),
    ):
        line(ax, [(x, Y_L), (x, 4.2)], C_L)
        line(ax, [(x, 4.2), (x, Y_N)], C_N)
        dot(ax, x, Y_L, C_L)
        dot(ax, x, Y_N, C_N)
        part(ax, x, 8.8, 3.2, 1.4, f"Relay {name}\nIN ← {gpio}", "#ebf8ff", "COM", "NO")
        part(ax, x, 4.2, 3.2, 1.6, load, fc, "dây 1", "dây 2")
    line(ax, [(23.4, 4.2), (23.4, Y_PE)], C_PE)
    dot(ax, 23.4, Y_PE, C_PE)
    ax.text(23.55, 3.0, "vỏ đèn\nkim loại", fontsize=9, color=C_PE, va="center")

    notes = [
        ("Mỗi relay chỉ dùng COM + NO, để trống NC. Jumper H. Dây điều khiển 1 mm².", "#222"),
        ("Bên 5 V: nguồn +5V → 5V ESP32 + VCC các relay; GND nối chung.   Phao (3,3 V): A1 → GPIO25, A2 → GND. "
         "KHÔNG đưa 220 V vào phao.", C_LV),
        ("KP36: chưa có áp, cặp chân đúng phải THÔNG; áp cao phải HỞ. Đo đồng hồ trước khi đấu.", "#222"),
        ("⚠ CẮT APTOMAT, thử không điện rồi mới đấu. Công tắc ở TẮT thì van và đèn VẪN có thể có điện.", C_L),
    ]
    for i, (t, c) in enumerate(notes):
        ax.text(-0.6, -0.5 - i * 0.75, t, fontsize=11.5, va="top", color=c, fontweight="bold" if c == C_L else "normal")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(OUT.resolve())


if __name__ == "__main__":
    main()
