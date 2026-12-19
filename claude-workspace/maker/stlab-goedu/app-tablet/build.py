#!/usr/bin/env python3
"""Gộp app-tablet/src thành bản cài như app: index.html (1 file) + index.html.gz + manifest.webmanifest + 3 biểu tượng.

Dùng:  python build.py [--out dist]
- Bỏ import/export của các module, giữ thứ tự phụ thuộc. sim.js / program.js (app v0.1, đã kiểm) được bọc trong hàm
  riêng để tên nội bộ (OPS, ...) không đụng tên trong proto2.js.
- Nhúng lessons.json (cấp 2) như hằng LESSONS_JSON; CSS (style.css + style2.css) + JS + 4 ảnh model-*.jpg (data:image/jpeg;base64). Mọi file đọc/ghi UTF-8.
"""
import argparse
import base64
import gzip
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
LESSONS_JSON = ROOT.parent / 'level-2-essential' / 'lessons' / 'lessons.json'
APP_V1 = ROOT.parent.parent / 'block-coding-car' / 'app' / 'src'   # xe luoi v1 dung chung voi block-coding-car


def read(path):
    return pathlib.Path(path).read_text(encoding='utf-8')


def strip_module(src):
    """Bỏ dòng import (mỗi import nằm trên 1 dòng) và từ khóa export."""
    src = re.sub(r'^import [^\n]*\n', '', src, flags=re.M)
    return re.sub(r'\bexport\s+', '', src)


def wrap(src, names):
    """Bọc module v1 trong hàm tự gọi, chỉ lộ ra các tên cần dùng."""
    return 'const { %s } = (() => {\n%s\nreturn { %s };\n})();\n' % (', '.join(names), strip_module(src), ', '.join(names))


def bundle():
    parts = [strip_module(read(ROOT / 'src' / n)) for n in ('net.js', 'proto2.js', 'proto3.js', 'proto4.js', 'models.js', 'link.js', 'cards.js')]
    parts.append(wrap(read(APP_V1 / 'sim.js'), ['expand', 'simulate']))
    parts.append(wrap(read(APP_V1 / 'program.js'), ['buildDoc']))
    # bai hoc cap 2: nhung nguyen lessons.json (nguon duy nhat) thanh 1 dong JS, lessons.js doc LESSONS_JSON
    lessons = json.loads(read(LESSONS_JSON))
    parts.append('const LESSONS_JSON = %s;' % json.dumps(lessons, ensure_ascii=False, separators=(',', ':')))
    parts += [strip_module(read(ROOT / 'src' / n)) for n in ('lessons.js', 'sim4.js', 'edit4.js', 'ui2.js', 'uinet.js', 'ui.js')]
    return '\n'.join(parts)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='dist')
    out = pathlib.Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)

    html = read(ROOT / 'src' / 'index.html')
    html = html.replace('/*CSS*/', read(ROOT / 'src' / 'style.css') + '\n' + read(ROOT / 'src' / 'style2.css'))
    html = html.replace('<!-- INLINE-SCRIPT -->', '<script>\n' + bundle() + '\n</script>')
    for name in ('car', 'car2', 'dog', 'fan'):
        data = base64.b64encode((ROOT / 'assets' / ('model-%s.jpg' % name)).read_bytes()).decode('ascii')
        html = html.replace('model-%s.jpg' % name, 'data:image/jpeg;base64,' + data)

    raw = html.encode('utf-8')
    (out / 'index.html').write_bytes(raw)
    (out / 'index.html.gz').write_bytes(gzip.compress(raw, 9, mtime=0))

    manifest = {
        'name': 'STLab – Lập trình robot',
        'short_name': 'STLab Robot',
        'lang': 'vi',
        'start_url': './',
        'display': 'standalone',
        'orientation': 'landscape',
        'background_color': '#ECF1EF',
        'theme_color': '#1E5A45',
        'icons': [
            {'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png', 'purpose': 'any'},
            {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
        ],
    }
    (out / 'manifest.webmanifest').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    for f in ('icon-192.png', 'icon-512.png', 'apple-touch-icon.png'):
        shutil.copyfile(ROOT / 'assets' / f, out / f)
    print('OK %s  index.html %d B, gz %d B' % (out, len(raw), (out / 'index.html.gz').stat().st_size))


if __name__ == '__main__':
    main()
