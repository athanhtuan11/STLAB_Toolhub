"""So do 220 V co chay tay (mo ca 2 van), cong tac YSAR2-311L co san -> docs/img/wiring-220v-manual.png.

Hong chi thong khi van PHAI (= TAY). Xanh chi thong khi van TRAI (= TU DONG). GIUA ca 2 ho = TAT bom.

Chay tay di qua chan NC (relay nghi). Mach motor giu nhu draw_220v_wiring.py. Truoc khi ve: kiem moi to hop.
Chay: python docs/draw_220v_manual.py
"""
from itertools import product

import draw_220v_wiring as d

OUT = d.OUT.with_name("wiring-220v-manual.png")
C_M = "#dd6b20"


def solve(pos, pump, v1, v2):
    """Tra ve tap nut co pha L. Relay: COM = thiet bi; van1 NO = L, bom NO = tiep diem xanh; NC ca hai = day TAY."""
    e = [("P", "AUTO" if pump else "M"), ("V1", "L" if v1 else "M"), ("V2", "L" if v2 else "M")]
    if pos == "TU DONG":
        e.append(("L", "AUTO"))
    if pos == "TAY":
        e.append(("L", "M"))
    live = {"L"}
    for _ in e:
        for a, b in e:
            if a in live or b in live:
                live |= {a, b}
    return live


def check():
    for pos, p, a, b in product(("TU DONG", "TAT", "TAY"), *[(0, 1)] * 3):
        n = solve(pos, p, a, b)
        if pos == "TU DONG":
            assert ("P" in n, "V1" in n, "V2" in n) == (bool(p), bool(a), bool(b)), "tu dong phai dung lenh ESP32"
        if pos == "TAT":
            assert ("P" in n, "V1" in n, "V2" in n) == (False, bool(a), bool(b)), "TAT: bom khong bao gio chay"
        if pos == "TAY":
            assert "V1" in n and "V2" in n and ("P" in n) == (not p), "TAY: 2 van luon mo; relay bom nghi thi bom chay"
    print("kiem 24 to hop: PASS")


def main():
    check()
    plt = d.plt
    fig, ax = plt.subplots(figsize=(17, 12), dpi=120)
    ax.set_xlim(-1, 25)
    ax.set_ylim(-3.6, 16)
    ax.axis("off")
    ax.text(12, 15.5, "pump-control – 220 VAC có chạy tay (mở cả 2 van)", ha="center", fontsize=17,
            fontweight="bold")
    for y, c, t in ((d.Y_L, d.C_L, "L"), (d.Y_N, d.C_N, "N")):
        d.line(ax, [(0.2, y), (24.4, y)], c, lw=3.6)
        ax.text(0, y, t, ha="right", va="center", fontsize=15, fontweight="bold", color=c)

    def column(x, y_load):
        d.line(ax, [(x, d.Y_L), (x, y_load)], d.C_L)
        d.line(ax, [(x, y_load), (x, d.Y_N)], d.C_N)
        d.dot(ax, x, d.Y_L, d.C_L)
        d.dot(ax, x, d.Y_N, d.C_N)

    # Bom
    column(2.4, 2.8)
    d.part(ax, 2.4, 11.6, 3.0, 1.2, "Khối XANH\nvặn TRÁI = TỰ ĐỘNG", "#c6f6d5", "", "", fs=8)
    d.box(ax, 3.1, 8.6, 4.4, 1.4, "Relay BƠM\nIN ← GPIO26", "#ebf8ff")
    d.pin(ax, 2.4, 10.0, "NO")
    d.pin(ax, 4.6, 10.0, "NC")
    d.pin(ax, 2.4, 8.6, "COM", below=True)
    d.part(ax, 2.4, 5.7, 3.2, 1.4, "KP36\náp cao thì HỞ", "#fed7d7", "1", "2 (đo lại)", ec="#c53030")
    d.part(ax, 2.4, 2.8, 3.2, 1.4, "Cuộn hút\ncontactor MC-22b", "#fefcbf", "A1", "A2")
    # Day TAY
    d.line(ax, [(7.6, d.Y_L), (7.6, 11.6)], d.C_L)
    d.dot(ax, 7.6, d.Y_L, d.C_L)
    d.line(ax, [(7.6, 11.6), (7.6, 10.9)], C_M)
    d.line(ax, [(4.6, 10.0), (4.6, 10.9), (15.6, 10.9), (15.6, 10.0)], C_M)
    d.line(ax, [(10.6, 10.9), (10.6, 10.0)], C_M)
    d.dot(ax, 10.6, 10.9, C_M)
    d.dot(ax, 7.6, 10.9, C_M)
    d.part(ax, 7.6, 11.6, 3.0, 1.2, "Khối HỒNG\nvặn PHẢI = TAY", "#fbb6ce", "", "", fs=8)
    ax.text(7.6, 10.6, "dây TAY", ha="center", va="top", fontsize=11, fontweight="bold", color=C_M)
    # Van bon
    column(12.8, 4.2)
    d.box(ax, 11.9, 8.6, 4.4, 1.4, "Relay VAN BỒN\nIN ← GPIO33", "#ebf8ff")
    d.pin(ax, 10.6, 10.0, "NC")
    d.pin(ax, 12.8, 10.0, "NO")
    d.pin(ax, 12.8, 8.6, "COM", below=True)
    d.part(ax, 12.8, 4.2, 3.2, 1.6, "Van UW-25 #1\nLÊN BỒN", "#f0fff4", "dây 1", "dây 2")
    # Van tuoi (nhu van bon)
    column(17.8, 4.2)
    d.box(ax, 16.9, 8.6, 4.0, 1.4, "Relay VAN TƯỚI\nIN ← GPIO32", "#ebf8ff")
    d.pin(ax, 15.6, 10.0, "NC")
    d.pin(ax, 17.8, 10.0, "NO")
    d.pin(ax, 17.8, 8.6, "COM", below=True)
    d.part(ax, 17.8, 4.2, 3.2, 1.6, "Van UW-25 #2\nTƯỚI VƯỜN", "#f0fff4", "dây 1", "dây 2")
    # Den: giu nhu cu
    for x, name, gpio, load, fc in ((22.2, "ĐÈN", "GPIO27", "Đèn trụ + đèn hắt\n(song song)", "#fffff0"),):
        column(x, 4.2)
        d.part(ax, x, 8.6, 3.2, 1.4, f"Relay {name}\nIN ← {gpio}", "#ebf8ff", "COM", "NO")
        d.part(ax, x, 4.2, 3.2, 1.6, load, fc, "dây 1", "dây 2")
    ax.text(23.2, 11.6, "giữ như cũ", ha="center", fontsize=11, color=d.C_LV)

    notes = [
        ("Dây cam cắt ngang dây đỏ không có chấm = KHÔNG nối.  Đèn và mạch motor qua contactor: giữ như cũ.", "#222"),
        ("GIỮA = TẮT bơm (van, đèn vẫn theo app).  Chỉ chạy TAY sau khi tắt mọi nút tưới / bơm trên app; app hỏng thì rút nguồn 5 V của ESP32.", "#222"),
        ("⚠ TAY: phao và hẹn giờ KHÔNG ngắt bơm – phải có người canh, bồn có ống tràn. KP36 vẫn ngắt.", d.C_L),
        ("⚠ CẮT APTOMAT, thử không điện rồi mới đấu. Ở GIỮA trong tủ VẪN có điện.", d.C_L),
        ("⚠ KHÔNG có dây đất: BẮT BUỘC RCD 30 mA, bấm TEST phải nhảy.", d.C_L),
    ]
    for i, (t, c) in enumerate(notes):
        ax.text(-0.6, 0.6 - i * 0.75, t, fontsize=11.5, va="top", color=c, fontweight="bold" if c == d.C_L else "normal")
    fig.savefig(OUT, bbox_inches="tight", facecolor="white")
    print(OUT.resolve())


if __name__ == "__main__":
    main()
