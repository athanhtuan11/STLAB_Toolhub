"""Sinh giao an in cho co (LESSONS.md) tu lessons.json - MOT nguon voi app (man Bai hoc).
  python make_lessons_md.py   -> LESSONS.md (cung thu muc). Doi bai: sua lessons.json roi chay lai."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'lessons.json'), encoding='utf-8'))
SHAPE = {'A': '▲ A', 'B': '★ B', 'C': '● C', 'D': '■ D'}
DEV = {'motor': 'khối motor', 'servo': 'khối servo', 'light': 'khối đèn', 'button': 'khối chạm'}
COL, NOTE = D['colors'], D['notes']
DIR = {'fwd': 'đi thẳng', 'back': 'lùi', 'left': 'rẽ trái', 'right': 'rẽ phải'}


def secs(v):
    return ('%g' % v).replace('.', ',') + ' giây'


def line(b):
    o, p = b['op'], SHAPE.get(b.get('port', ''), '')
    if o == 'motor_on':
        t = 'mãi (không chờ)' if b.get('secs', 1) == 0 else 'trong ' + secs(b.get('secs', 1))
        return 'Motor %s quay %s %d %% %s' % (p, 'xuôi' if b.get('dir', 1) == 1 else 'ngược', b.get('speed', 50), t)
    if o == 'motor_off':
        return 'Dừng motor %s' % p
    if o == 'drive':
        return 'Xe %s %d %% trong %s' % (DIR[b.get('dir', 'fwd')], b.get('speed', 50), secs(b.get('secs', 1)))
    if o == 'servo':
        return 'Servo %s quay tới %d°' % (p, b.get('angle', 90))
    if o == 'light':
        return 'Đèn %s màu %s' % (p, COL[b.get('color', 0)])
    if o == 'matrix':
        rows = [b['img'][i * 5:i * 5 + 5].replace('1', '■').replace('0', '·') for i in range(5)]
        return 'Ma trận màu %s: `%s`' % (COL[b.get('color', 3)], ' / '.join(rows))
    if o == 'matrix_off':
        return 'Tắt ma trận'
    if o == 'sound':
        return 'Nốt %s trong %s' % (NOTE[b.get('note', 0)], secs(b.get('secs', 0.5)))
    if o == 'wait':
        return 'Chờ ' + secs(b.get('secs', 1))
    if o == 'wait_touch':
        return 'Chờ tới khi chạm khối chạm %s' % p
    if o == 'wait_btn':
        return 'Chờ tới khi nhấn nút Chọn'
    if o == 'repeat':
        return 'Lặp ' + ('mãi mãi' if b.get('n', 2) == 0 else '%d lần' % b.get('n', 2))
    if o == 'when_btn':
        return 'Khi nhấn nút Chọn'
    if o == 'when_touch':
        return 'Khi chạm khối chạm %s' % p
    return o


def prog_md(blocks, depth=0):
    out = []
    for b in blocks:
        out.append('  ' * depth + '- ' + line(b))
        if 'body' in b:
            out += prog_md(b['body'], depth + 1)
    return out


md = ['# Bài học cấp 2 (6–10 tuổi) – STLab GoEdu', '',
      '_Sinh tự động từ `lessons.json` bằng `make_lessons_md.py` – không sửa tay. App (Cấp 2 → Bài học) dùng cùng nội dung._', '',
      '## An toàn chung (đọc cho cả lớp trước mỗi buổi)'] + ['- ' + s for s in D['safety_common']] + ['']
for i, L in enumerate(D['lessons'], 1):
    md += ['## Bài %d. %s (%d phút)' % (i, L['title'], L['minutes']), '', '**Mục tiêu:** ' + L['goal'], '',
           '**Học được:** ' + '; '.join(L['concepts']), '', '**Cần lấy:**']
    md += ['- %s × %d (%s)' % (p['name'], p['qty'], p['src']) for p in L['parts']]
    if L['ports']:
        md += ['', '**Cắm cổng:** ' + ' · '.join('%s ← %s' % (SHAPE[k], DEV[v]) for k, v in sorted(L['ports'].items()))]
    for head, key in (('Lắp', 'build'), ('Cắm cáp và nối app', 'connect'), ('Lập trình', 'program_steps'), ('Kiểm tra', 'check')):
        md += ['', '**%s:**' % head] + ['%d. %s' % (j, s) for j, s in enumerate(L[key], 1)]
    md += ['', '**Chương trình mẫu (cho cô):**'] + prog_md(L['program']['prog'])
    for ev in L['program'].get('on', []):
        md += prog_md([ev])
    md += ['', '**Thử thách:** ' + L['challenge'], '', '> Ghi chú cho cô: ' + L['teacher'], '']
open(os.path.join(HERE, 'LESSONS.md'), 'w', encoding='utf-8').write('\n'.join(md))
print('LESSONS.md: %d bai' % len(D['lessons']))
