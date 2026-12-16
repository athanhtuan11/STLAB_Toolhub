"""Luu anh linh kien Tuan gui vao thu vien linh kien (Tuan 2026-12-16: "nho luu hinh anh linh kien vao thu vien linh kien").
Anh dan vao chat Claude Code chi nam o thu muc TAM cua phien (%TEMP%/claude/<...>/<phien>/images/N.jpg) -> het phien la mat
(anh L9110S 2026-12-16 da mat nhu vay). Script chep anh ve tools/parts-library/images/<id>/<yyyymmdd>-<goc-chup>.jpg,
thu canh dai ve <= 1600 px (du doc so tren bo, nhe cho git), roi in doan YAML de dan vao components.yaml (muc anh:).

Lenh:
  python tools/parts-library/add_image.py --latest 5                       # liet ke 5 anh dan gan nhat (moi phien)
  python tools/parts-library/add_image.py --id l9110s --view top --src <duong-dan-anh> [--note "..."]
  python tools/parts-library/add_image.py --id l9110s --view top --src latest   # lay anh dan moi nhat (thu muc tam)
  python tools/parts-library/add_image.py --id l9110s --view top --src session  # anh khong ra thu muc tam: lay tu lich su phien (session:2 = anh truoc do)
Khong ghi de: trung ten thi them -2, -3."""
import argparse, datetime, glob, os, re, sys
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(os.environ.get('TEMP', os.environ.get('TMP', '')), 'claude')
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.heic')


def from_session(k=1):
    """Anh dan moi nhat trong lich su phien (~/.claude/projects/*/*.jsonl, base64) - dung khi anh KHONG ra thu muc tam.
    k = thu tu tu cuoi (1 = moi nhat). Bo qua anh do Claude tu doc (render/preview): chi lay anh co ICC (anh chup dien thoai/may anh)
    hoac anh nam trong tin nhan cua Tuan."""
    import base64, json, tempfile
    proj = os.path.join(os.path.expanduser('~'), '.claude', 'projects')
    fs = sorted(glob.glob(os.path.join(proj, '*', '*.jsonl')), key=os.path.getmtime, reverse=True)[:3]
    found = []
    def walk(o):
        if isinstance(o, dict):
            if o.get('type') == 'image' and isinstance(o.get('source'), dict) and o['source'].get('type') == 'base64':
                yield o['source']
            for v in o.values():
                yield from walk(v)
        elif isinstance(o, list):
            for v in o:
                yield from walk(v)
    for f in fs:
        for line in open(f, encoding='utf-8'):
            if '"image"' not in line or 'tool_result' in line[:400]:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            for src in walk(d):
                found.append(src)
        if found:
            break
    if len(found) < k:
        return None
    src = found[-k]
    p = os.path.join(tempfile.gettempdir(), 'parts-library-session.%s' % ('png' if 'png' in src.get('media_type', '') else 'jpg'))
    open(p, 'wb').write(base64.b64decode(src['data']))
    return p


def pasted(n):
    fs = [f for f in glob.glob(os.path.join(TMP, '*', '*', 'images', '*')) if f.lower().endswith(EXT)]
    return sorted(fs, key=os.path.getmtime, reverse=True)[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--latest', type=int, help='liet ke N anh dan gan nhat roi thoat')
    ap.add_argument('--id', help='id linh kien trong components.yaml (kebab-case, khong dau)')
    ap.add_argument('--view', default='top', help='goc chup: top / bottom / side / label / do-thuoc ... (kebab-case)')
    ap.add_argument('--src', help="duong dan anh, hoac 'latest' = anh dan moi nhat")
    ap.add_argument('--note', default='', help='ghi chu ngan (vd: "Tuan do lo 2,5 x 6")')
    ap.add_argument('--max', type=int, default=1600, help='canh dai toi da (px)')
    a = ap.parse_args()
    if a.latest:
        for f in pasted(a.latest):
            print(datetime.datetime.fromtimestamp(os.path.getmtime(f)).strftime('%Y-%m-%d %H:%M'), f)
        return 0
    if not (a.id and a.src):
        ap.error('can --id va --src (hoac --latest N)')
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.id) or not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.view):
        ap.error('--id / --view phai kebab-case khong dau')
    src = a.src
    if src.startswith('session'):
        k = int(src.split(':')[1]) if ':' in src else 1
        src = from_session(k)
        if not src:
            print('KHONG THAY anh trong lich su phien -> xin Tuan gui lai'); return 2
        print('Lay tu lich su phien:', src, '-> XEM LAI bang Read truoc khi tin la dung anh')
    elif src == 'latest':
        p = pasted(1)
        if not p:
            print('KHONG THAY anh dan trong', TMP, '-> xin Tuan gui lai hoac chep file vao may'); return 2
        src = p[0]
    if not os.path.isfile(src):
        print('KHONG CO FILE', src); return 2
    day = datetime.date.today().strftime('%Y%m%d')
    d = os.path.join(HERE, 'images', a.id)
    os.makedirs(d, exist_ok=True)
    base = os.path.join(d, '%s-%s' % (day, a.view)); dst = base + '.jpg'; k = 2
    while os.path.exists(dst):
        dst = '%s-%d.jpg' % (base, k); k += 1
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    w0, h0 = im.size
    im.thumbnail((a.max, a.max))
    im.save(dst, quality=88)
    rel = os.path.relpath(dst, HERE).replace('\\', '/')
    print('DA LUU', rel, '(%dx%d -> %dx%d, %d KB)' % (w0, h0, im.size[0], im.size[1], os.path.getsize(dst) // 1024))
    print('--- dan vao components.yaml, muc id: %s ---' % a.id)
    print('    anh:')
    print('      - {file: %s, goc: %s, ngay: %s%s}' % (rel, a.view, datetime.date.today().isoformat(),
                                                   ', ghi_chu: "%s"' % a.note if a.note else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
