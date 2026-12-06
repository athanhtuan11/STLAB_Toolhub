"""Ghep 4 anh render_block.py thanh contact sheet co chu thich (xoa anh tam).
  python make_sheet.py <out_prefix> <png> "<tieu de>" "<dong phu>" "<c1>|<c2>|<c3>|<c4>"   (\n trong chu thich = xuong dong)"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
pre, out, title, sub, caps = sys.argv[1:6]
caps = [c.replace(chr(92) + 'n', chr(10)) for c in caps.split('|')]
f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 26); fb = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 34)
W = 900; S = Image.new('RGB', (W * 2, W * 2 + 220), 'white'); d = ImageDraw.Draw(S)
d.text((30, 20), title, font=fb, fill='black'); d.text((30, 70), sub, font=f, fill='#333')
for i in range(4):
    fn = '%s-%d.png' % (pre, i + 1); im = Image.open(fn).convert('RGB'); x = (i % 2) * W; y = 120 + (i // 2) * (W + 50)
    S.paste(im, (x, y + 50)); d.multiline_text((x + 20, y + 2), caps[i] if i < len(caps) else '', font=f, fill='black'); os.remove(fn)
S.resize((S.width * 6 // 10, S.height * 6 // 10)).save(out); print('OK', out)
