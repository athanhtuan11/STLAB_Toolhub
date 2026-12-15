"""Xuat WIRING.pdf = WIRING.md + 11 so do day tung nhom (ve tu hub-wiring.yaml bang toolhub/wiring.py, giong trang Toolhub).
Chay (venv Toolhub co wireviz + graphviz):
    studio/.venv/Scripts/python.exe maker/stlab-goedu/hardware/make_wiring_pdf.py
Ra: hardware/WIRING.pdf (anh tam o hardware/build/, khong len git)."""
import shutil, subprocess, sys
from pathlib import Path
import yaml

HW = Path(__file__).resolve().parent
WS = HW.parents[2]
sys.path.insert(0, str(WS / 'studio'))
from toolhub import wiring  # noqa: E402

YAML = HW / 'hub-wiring.yaml'
BUILD = HW / 'build'
BUILD.mkdir(exist_ok=True)
data = wiring.load(YAML)
raw = yaml.safe_load(YAML.read_text(encoding='utf-8'))
P = raw['parts']
def lab(e):
    k, pin = e.split('.', 1)
    return f"{P[k]['label'].split(' (')[0].split(' – ')[0]} · **{pin}**"
parts = ['\n## 5. Bảng dây từng nhóm (sinh tự động từ hub-wiring.yaml)\n',
         'Đi dây theo bảng; hình sơ đồ dưới mỗi bảng để nhìn tổng quan (xem to trên Toolhub: Dự án → STLab GoEdu → Hướng dẫn). '
         'Màu = màu dây nên dùng.\n']
for g, title in data['groups'].items():
    rows = [w for w in raw['wires'] if w.get('group') == g]
    parts.append(f'\n**{title} ({len(rows)} dây)**\n\n| # | Từ | Tới | Màu | Ghi chú |\n|---|---|---|---|---|\n')
    for i, w in enumerate(rows, 1):
        note = str(w.get('note', '')).replace('|', '/')
        parts.append(f"| {i} | {lab(w['from'])} | {lab(w['to'])} | {wiring.COLOR_VN.get(w.get('color'), w.get('color', ''))} | {note} |\n")
    svg = wiring.svg(YAML, group=g)
    if 'xmlns=' not in svg[:400]:
        svg = svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    f = BUILD / f'wiring-{g}.svg'
    f.write_text(svg, encoding='utf-8')
    parts.append(f'\n![{title}]({f.as_posix()})\n')
md = (HW / 'WIRING.md').read_text(encoding='utf-8').replace('<!-- wiring -->', '') + ''.join(parts)
tmp = BUILD / 'WIRING.md'
tmp.write_text(md, encoding='utf-8')
subprocess.run([sys.executable, str(WS / 'tools/print/scripts/assembly-pdf.py'), str(tmp)], check=True)
shutil.copy2(BUILD / 'WIRING.pdf', HW / 'WIRING.pdf')
print('WIRING PDF ->', HW / 'WIRING.pdf', f'({len(data["groups"])} so do)')
