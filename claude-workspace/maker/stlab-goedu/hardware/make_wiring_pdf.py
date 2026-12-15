"""Xuat WIRING.pdf = WIRING.md + THU TU LAP (moi buoc: dua linh kien nao vao dau + bang day han o buoc do) + phu luc so do.
Thu tu lap: muc `assembly` trong hub-wiring.yaml. Moi day tu xep vao buoc ma ca 2 dau da co mat (buoc muon nhat cua 2 part);
trong 1 buoc, day cham cell han SAU CUNG. Gate: moi part dung 1 buoc, moi day dung 1 buoc -> sai thi exit 1, khong xuat PDF.
Chay (venv Toolhub co wireviz + graphviz):
    studio/.venv/Scripts/python.exe maker/stlab-goedu/hardware/make_wiring_pdf.py [--check]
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
data = wiring.load(YAML)                      # kiem chan/mau/nhom nhu Toolhub
raw = yaml.safe_load(YAML.read_text(encoding='utf-8'))
P, W, A = raw['parts'], raw['wires'], raw['assembly']
CELL = {'cell1', 'cell2'}

# ---------------------------------------------------------------- gate thu tu lap
loi = []
step_of = {}
for i, s in enumerate(A):
    for p in s['parts']:
        if p in step_of:
            loi.append(f"part {p} o 2 buoc {A[step_of[p]]['id']} + {s['id']}")
        step_of[p] = i
for p in P:
    if p not in step_of:
        loi.append(f'part {p} chua co buoc lap')
for p in step_of:
    if p not in P:
        loi.append(f'buoc lap co part la {p}')
pk = lambda e: e.split('.', 1)[0]
wires_in = [[] for _ in A]
for w in W:
    a, b = pk(w['from']), pk(w['to'])
    if a in step_of and b in step_of:
        wires_in[max(step_of[a], step_of[b])].append(w)
for i, ws in enumerate(wires_in):
    ws.sort(key=lambda w: (pk(w['from']) in CELL or pk(w['to']) in CELL))   # day cham cell cuoi
n = sum(map(len, wires_in))
if n != len(W):
    loi.append(f'xep duoc {n}/{len(W)} day')
print(f"THU TU LAP: {len(A)} buoc, {len(P)} linh kien, {n}/{len(W)} day", '- PASS' if not loi else '- FAIL')
for e in loi:
    print('  LOI', e)
if loi:
    sys.exit(1)
if '--check' in sys.argv:
    sys.exit(0)

# ---------------------------------------------------------------- markdown
def ten(k):
    return P[k]['label'].split(' (')[0].split(' – ')[0]

def lab(e):
    k, pin = e.split('.', 1)
    return f'{ten(k)} · **{pin}**'

BUILD.mkdir(exist_ok=True)
md = [(HW / 'WIRING.md').read_text(encoding='utf-8').replace('<!-- wiring -->', '')]
md.append('\n## 5. Thứ tự lắp – đưa linh kiện vào + đi dây (sinh tự động từ hub-wiring.yaml)\n')
md.append('Làm **đúng thứ tự** các bước dưới. Mỗi bước: đưa linh kiện vào đúng chỗ, rồi hàn các dây trong bảng – bảng chỉ có dây mà '
          'cả 2 đầu đã có mặt, nên không phải hàn trước rồi tháo. Đánh dấu ☐ khi xong từng dây. Màu = màu dây nên dùng. '
          'Khối ngoại vi (K1–K4) làm riêng; hub (H1–H8) làm theo thứ tự, **pin luôn cuối cùng**.\n')
for i, s in enumerate(A):
    md.append(f"\n## Bước {s['id']} – {s['title']}\n")
    md.append(f"**Linh kiện:** {', '.join(ten(p) for p in s['parts'])}\n\n")
    md.append(f"**Đặt vào:** {s['where']}\n\n")
    md.append(f"**Cách làm:** {s['how']}\n")
    ws = wires_in[i]
    if ws:
        md.append('\n| ☐ | # | Từ | Tới | Màu | Ghi chú |\n|---|---|---|---|---|---|\n')
        for j, w in enumerate(ws, 1):
            note = str(w.get('note', '')).replace('|', '/')
            mau = wiring.COLOR_VN.get(w.get('color'), w.get('color', ''))
            md.append(f"| ☐ | {j} | {lab(w['from'])} | {lab(w['to'])} | {mau} | {note} |\n")
    else:
        md.append('\nBước này chưa hàn dây (dây nối ở các bước sau).\n')
md.append('\n## Phụ lục – Sơ đồ tổng quan từng nhóm\n')
md.append('Hình vẽ như trang Toolhub (Dự án → STLab GoEdu → Hướng dẫn) – in ra nhỏ, chỉ để nhìn tổng quan; đi dây theo bảng các bước.\n')
for g, title in data['groups'].items():
    svg = wiring.svg(YAML, group=g)
    if 'xmlns=' not in svg[:400]:
        svg = svg.replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
    f = BUILD / f'wiring-{g}.svg'
    f.write_text(svg, encoding='utf-8')
    md.append(f'\n![{title}]({f.as_posix()})\n')
tmp = BUILD / 'WIRING.md'
tmp.write_text(''.join(md), encoding='utf-8')
subprocess.run([sys.executable, str(WS / 'tools/print/scripts/assembly-pdf.py'), str(tmp)], check=True)
shutil.copy2(BUILD / 'WIRING.pdf', HW / 'WIRING.pdf')
print('WIRING PDF ->', HW / 'WIRING.pdf')
