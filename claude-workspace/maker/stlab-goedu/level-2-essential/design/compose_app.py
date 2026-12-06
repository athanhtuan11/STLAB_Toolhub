#!/usr/bin/env python3
"""Ghép app-contact-sheet.png (1200 px rộng) từ ui-mockups/app-{A,B,C}-*.png. Chữ tiếng Việt: Segoe UI."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
U = os.path.join(HERE, "ui-mockups")
F = lambda n, s: ImageFont.truetype(rf"C:\Windows\Fonts\{n}", s)
B, R = "segoeuib.ttf", "segoeui.ttf"
W, M, G = 1200, 16, 12
CW = (W - 2 * M - 2 * G) // 3
CH = int(CW * 1024 / 1366)
NAMES = ["1-soan-hinh", "2-soan-chu", "3-thiet-bi", "4-bai-hoc", "5-ma-tran"]
CAP = ["Soạn: khối hình", "Soạn: khối chữ (cùng chương trình)", "Thiết bị / cổng trực tiếp", "Bài học: thử thách", "Vẽ ma trận 5×5"]
V = [
 ("A", "Xưởng ngang", "Kho khối cột trái, nền soạn rộng, thanh cổng ở đáy",
  "+ Quen kiểu 'kho trái – nền giữa', khối chữ dọc rất rõ, thấy cổng suốt lúc soạn",
  "- Kho chiếm 292 px, khối hình xếp được ít hơn; cổng chỉ là hàng chip, chưa gắn với hub"),
 ("B", "Hub ở giữa", "Hình hub + 4 cổng luôn ở trên, soạn ở dưới, kho nằm ngang đáy",
  "+ Bé thấy rõ 'khối nào cắm cổng nào'; liên hệ mô hình thật mạnh; thiết bị/ma trận cùng hub",
  "- Hub chiếm ~190 px chiều cao: chương trình dài phải cuộn; khối chữ chật nhất"),
 ("C", "Kho dưới, nối tiếp cấp 1", "Kho khối ở đáy như app cấp 1, cổng thu gọn trên thanh đầu",
  "+ Giống app cấp 1 nhất → lên cấp không bỡ ngỡ; nền soạn lớn nhất; dễ code nhất",
  "- Thanh trên đông; khối chữ phải đổi kho sang cột trái (2 bố cục); ít 'hub'"),
]
H1 = 70; HV = 112
total = H1 + len(V) * (HV + 2 * (CH + 26) + 8) + 50
img = Image.new("RGB", (W, total), "#F4F7F5")
d = ImageDraw.Draw(img)
d.rectangle([0, 0, W, H1], fill="#1E3A2F")
d.text((M, 8), "STLab GoEdu – app cấp 2 (6–10 tuổi), bước 0 giao diện", font=F(B, 26), fill="white")
d.text((M, 42), "Khuyến nghị: B 'Hub ở giữa' (dự phòng C). Khổ ngang 1366×1024; khối hình ↔ khối chữ cùng 1 chương trình; ảnh phác, chưa có code.", font=F(R, 14), fill="#CFE4DA")
y = H1 + 6
for key, name, sub, pro, con in V:
    d.text((M, y), key, font=F(B, 34), fill="#1E5A45")
    d.text((M + 36, y + 2), name, font=F(B, 24), fill="#16231D")
    d.text((M + 36, y + 31), sub, font=F(R, 14), fill="#4b6258")
    d.text((M, y + 54), pro, font=F(R, 13), fill="#146B30")
    d.text((M, y + 74), con, font=F(R, 13), fill="#9A2B21")
    y += HV
    for i in range(6):
        r, c = divmod(i, 3)
        x = M + c * (CW + G)
        yy = y + r * (CH + 26)
        if i < 5:
            im = Image.open(os.path.join(U, f"app-{key}-{NAMES[i]}.png")).convert("RGB").resize((CW, CH), Image.LANCZOS)
            img.paste(im, (x, yy + 20))
            d.rectangle([x - 1, yy + 19, x + CW, yy + 20 + CH], outline="#C9D6D0")
            d.text((x, yy), f"{key}{i+1}  {CAP[i]}", font=F(B, 14), fill="#16231D")
    # ô chú thích thứ 6
    x = M + 2 * (CW + G); yy = y + (CH + 26)
    d.rounded_rectangle([x, yy + 20, x + CW, yy + 20 + CH], radius=14, fill="#fff", outline="#C9D6D0")
    d.text((x + 12, yy + 30), f"{key} · {name}", font=F(B, 16), fill="#1E5A45")
    notes = {"A": ["Nhóm màu: xanh chuyển động,", "cam sự kiện, tím đèn/âm,", "vàng điều khiển (như cấp 1).", "Nút Dừng luôn đỏ, to.", "Khối hình: +/− đổi số;", "khối chữ: ô số + thả xuống."],
             "B": ["Chạm cổng trên hub để xem", "số đo / thử motor ngay.", "Kho khối nằm ngang đáy,", "Hình ↔ Chữ ở thanh trên.", "Bài học: 1 thử thách lớn", "+ dải thẻ nhỏ bên dưới."],
             "C": ["Soạn hình: kho ở đáy (như", "cấp 1). Soạn chữ: kho sang", "cột trái. Cổng thu gọn ở", "thanh trên. Thiết bị: mỗi", "cổng 1 hàng to. Bài học:", "danh sách dọc, sao xám/vàng."]}[key]
    for k, t in enumerate(notes):
        d.text((x + 12, yy + 58 + k * 22), t, font=F(R, 14), fill="#46594f")
    y += 2 * (CH + 26) + 8
d.text((M, total - 30), "Sao = đã làm xong, không chấm điểm. Biểu tượng + khối vẽ riêng của STLab, không dùng hình LEGO/Scratch. TODO: giao thức Wi-Fi/BLE hub cấp 2 chưa chốt.", font=F(R, 12), fill="#7d9088")
img.save(os.path.join(HERE, "app-contact-sheet.png"))
print(img.size)
