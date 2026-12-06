"""Ghep anh render (_render/*.png) -> concepts/*.png + contact-sheet.png. Chay: python compose.py (can Pillow, font Arial)."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
R, C = os.path.join(HERE, "_render"), os.path.join(HERE, "concepts")
FB, FR = r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"
f = lambda p, s: ImageFont.truetype(p, s)
BG, INK, SUB = (244, 247, 245), (23, 38, 33), (88, 104, 98)


def img(n, w):
    im = Image.open(os.path.join(R, n + ".png")).convert("RGB")
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def wrap(d, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def grid(title, sub, names, caps, out, cols=2, w=800):
    ims = [img(n, w) for n in names]
    h = ims[0].height
    rows = (len(ims) + cols - 1) // cols
    top = 96
    sheet = Image.new("RGB", (cols * w, top + rows * (h + 34)), BG)
    d = ImageDraw.Draw(sheet)
    d.text((20, 14), title, font=f(FB, 30), fill=INK)
    d.text((20, 56), sub, font=f(FR, 20), fill=SUB)
    for i, (im, c) in enumerate(zip(ims, caps)):
        x, y = (i % cols) * w, top + (i // cols) * (h + 34)
        sheet.paste(im, (x, y + 34))
        d.text((x + 14, y + 6), c, font=f(FB, 19), fill=INK)
    sheet.save(out)


H = {"A": ("Hub A \"Phiên ngang\" 12x8 núm: 95,8 x 63,8 x 47,8 mm", ["hubA_iso", "hubA_rear", "hubA_top", "hubA_car"]),
     "B": ("Hub B \"Khối vuông\" 10x10 núm: 79,8 x 79,8 x 47,8 mm", ["hubB_iso", "hubB_rear", "hubB_top", "hubB_car"]),
     "C": ("Hub C \"Bậc thang\" 12x8 núm: 95,8 x 63,8 x 28,6 (trước) / 47,8 (sau) mm", ["hubC_iso", "hubC_rear", "hubC_top", "hubC_car"])}
CAPS = ["Góc trước-phải", "Góc sau-trái", "Nhìn từ trên", "Lắp xe: hub + 2 khối motor + dây cắm"]
for k, (t, ns) in H.items():
    grid(t, "STLab GoEdu cấp A – bước 0 giao diện (khối nhựa PETG: thân vàng #F5C400 + nắp trắng có núm)", ns, CAPS,
         os.path.join(C, f"hub-{k}.png"))

grid("Khối motor có encoder (xanh dương) 8x4 núm: 63,8 x 31,8 x 28,6 mm", "Trục chữ thập + vạch chia góc; jack RJ45 đầu khối; khoang motor ~40x24x24 mm (TODO: chưa chọn motor)",
     ["motor_rear", "motor_iso", "motor_top"], ["Mặt trục ra (hông) + jack", "Mặt lỗ chốt + dấu STLAB", "Nhìn từ trên"],
     os.path.join(C, "motor-encoder.png"))
grid("Khối cảm biến màu (cam) 6x4 núm: 47,8 x 31,8 x 28,6 mm", "Nhìn xuống sàn: cửa sổ đáy có 4 LED trắng + ô cảm biến (TODO: chọn module)",
     ["color_iso", "color_under", "color_scene"], ["Mặt trên: 3 chấm RGB", "Mặt đáy: cửa sổ cảm biến", "Dùng: đọc ô màu trên sàn"],
     os.path.join(C, "sensor-color.png"))
grid("Khối cảm biến khoảng cách (cam) 8x4 núm: 63,8 x 31,8 x 28,6 mm", "Đôi \"mắt\" O16 (module siêu âm 2 mắt hoặc ToF – TODO chọn); dấu sóng âm trên nắp",
     ["dist_iso", "dist_rear", "dist_scene"], ["Mặt trước: đôi mắt", "Mặt sau: lỗ chốt + STLAB", "Dùng: đo khoảng cách tới tường"],
     os.path.join(C, "sensor-distance.png"))

# ---------------- contact sheet
W = 1200
cw = W // 3
d0 = Image.new("RGB", (10, 10))
dd = ImageDraw.Draw(d0)
HUBTXT = {
    "A": ("A  Phiên ngang", "12x8 núm · 95,8 x 63,8 x 47,8 mm",
          "+ Dễ in/ráp nhất, cùng khuôn cấp 0, 2 cổng mỗi đầu, hai mặt dài đầy lỗ chốt để gắn thêm",
          "- Hơi \"hộp\", dây cắm vòng ra hai bên, đầu hub phải chừa ~36 mm cho phích"),
    "B": ("B  Khối vuông", "10x10 núm · 79,8 x 79,8 x 47,8 mm",
          "+ Cùng chân 10x10 với bộ não cấp 0, 4 cổng 1 mặt, hình + màu to, dây gọn về phía sau",
          "- Mặt cổng chen 2 hàng (cần jack xếp chồng, TODO), ít lỗ chốt; trong chật (pin 65 trong 76,6)"),
    "C": ("C  Bậc thang", "12x8 núm · 95,8 x 63,8 x 28,6 (trước) / 47,8 (sau) mm",
          "+ Mặt dốc 45° đưa ma trận + 3 nút lên mắt bé; 4 cổng 1 hàng; sàn núm phía trước; đẹp nhất",
          "- Vỏ 2 mức, nắp dốc phức tạp hơn; tháp sau hẹp 31,9 mm (DevKit 25,4 vừa khít)"),
}
blocks = []
for k in "ABC":
    t, dim, pro, con = HUBTXT[k]
    ims = [img(n, cw) for n in H[k][1][:1] + H[k][1][1:2] + H[k][1][3:4]]
    hh = ims[0].height
    cap_lines = wrap(dd, pro, f(FR, 15), W - 28) + wrap(dd, con, f(FR, 15), W - 28)
    capH = 40 + 20 * len(cap_lines) + 8
    blk = Image.new("RGB", (W, capH + hh), BG)
    d = ImageDraw.Draw(blk)
    d.text((14, 6), t, font=f(FB, 24), fill=INK)
    d.text((14 + d.textlength(t, font=f(FB, 24)) + 16, 12), dim, font=f(FB, 17), fill=(30, 90, 70))
    y = 40
    for ln in cap_lines:
        d.text((14, y), ln, font=f(FR, 15), fill=SUB if ln.startswith("-") or ln.startswith("+") or True else INK)
        y += 20
    for i, im in enumerate(ims):
        blk.paste(im, (i * cw, capH))
    blocks.append(blk)
PART = [("Motor có encoder (xanh dương)", "8x4 núm · 63,8 x 31,8 x 28,6 mm", "Trục chữ thập + vạch chia góc; motor TODO.", "motor_rear"),
        ("Cảm biến màu (cam)", "6x4 núm · 47,8 x 31,8 x 28,6 mm", "Nhìn xuống sàn, 4 LED trắng; module TODO.", "color_under"),
        ("Cảm biến khoảng cách (cam)", "8x4 núm · 63,8 x 31,8 x 28,6 mm", "Đôi mắt O16; module siêu âm/ToF TODO.", "dist_iso")]
pimgs = [img(p[3], cw) for p in PART]
ph = pimgs[0].height
pb = Image.new("RGB", (W, 88 + ph), BG)
d = ImageDraw.Draw(pb)
for i, (t, dim, note, _) in enumerate(PART):
    x = i * cw + 14
    d.text((x, 6), t, font=f(FB, 19), fill=INK)
    d.text((x, 32), dim, font=f(FB, 15), fill=(30, 90, 70))
    for j, ln in enumerate(wrap(d, note, f(FR, 15), cw - 28)):
        d.text((x, 54 + j * 18), ln, font=f(FR, 15), fill=SUB)
    pb.paste(pimgs[i], (i * cw, 88))
blocks.append(pb)
head = Image.new("RGB", (W, 92), (30, 62, 52))
d = ImageDraw.Draw(head)
d.text((16, 10), "STLab GoEdu cấp A (6–10 tuổi) – bước 0 giao diện", font=f(FB, 30), fill=(255, 255, 255))
d.text((16, 52), "Khuyến nghị: C \"Bậc thang\" (dự phòng A – cùng đế 12x8, cùng ruột). Lưới 8 mm, núm O5,10, lỗ chốt hông O4,92 bước 8. Ảnh phác – chưa vẽ ruột.",
       font=f(FR, 16), fill=(222, 240, 232))
H_total = 92 + sum(b.height for b in blocks) + 8 * len(blocks)
sheet = Image.new("RGB", (W, H_total), BG)
y = 0
sheet.paste(head, (0, 0)); y = 92
for b in blocks:
    sheet.paste(b, (0, y)); y += b.height + 8
sheet.save(os.path.join(HERE, "contact-sheet.png"))
print("OK", sheet.size)
