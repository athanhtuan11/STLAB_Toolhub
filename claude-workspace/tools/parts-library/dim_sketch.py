"""Ve HINH DUYET KICH THUOC 2D cho 1 bo mach / linh kien (nhin tu tren) de Tuan xac nhan TRUOC khi dung CAD (2026-12-16).

Ly do: so do truyen bang chu ("cach mep 2,5 x 6") de hieu nham truc -> L9110S sua 4 vong. Hinh co ten canh (cuc vit, hang chan...)
+ duong kich thuoc tu mep gan nhat + tam-tam, Tuan nhin 1 lan la biet dung/sai.

Dung:  python tools/parts-library/dim_sketch.py <spec.json> <out.png>
spec.json:
{
  "title": "L9110S 2 kenh",
  "w": 24.0, "l": 29.0,                      # w = canh ngang (X), l = canh doc (Y), mm
  "edges": {"top": "2 cuc vit MOTOR B | A", "bottom": "hang chan B-1A..A-1B", "left": "", "right": ""},
  "holes": [{"x": 2.6, "y": 6.0, "d": 3.0}, ...],   # x tu canh TRAI, y tu canh DUOI (mm)
  "parts": [{"name": "cuc vit", "x": 2, "y": 29, "w": 20, "h": 8, "over": 1.0}],  # tuy chon: khoi phu (giu cho)
  "notes": ["Tuan do 2026-12-16", "TODO do tam-tam ngang"]
}
"""
import json, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle


def dim(ax, p0, p1, off, txt, vertical=False, col='#c0392b'):
    """Duong kich thuoc tu p0 -> p1, day lech off (mm)."""
    (x0, y0), (x1, y1) = p0, p1
    if vertical:
        xs = x0 + off
        ax.plot([x0, xs], [y0, y0], lw=0.4, c=col); ax.plot([x1, xs], [y1, y1], lw=0.4, c=col)
        ax.annotate('', (xs, y1), (xs, y0), arrowprops=dict(arrowstyle='<->', lw=0.8, color=col))
        ax.text(xs + 0.4 * (1 if off >= 0 else -1), (y0 + y1) / 2, txt, color=col, fontsize=9, va='center',
                ha='left' if off >= 0 else 'right', rotation=0)
    else:
        ys = y0 + off
        ax.plot([x0, x0], [y0, ys], lw=0.4, c=col); ax.plot([x1, x1], [y1, ys], lw=0.4, c=col)
        ax.annotate('', (x1, ys), (x0, ys), arrowprops=dict(arrowstyle='<->', lw=0.8, color=col))
        ax.text((x0 + x1) / 2, ys + 0.4 * (1 if off >= 0 else -1), txt, color=col, fontsize=9, ha='center',
                va='bottom' if off >= 0 else 'top')


def fmt(v):
    return ('%.2f' % v).rstrip('0').rstrip('.').replace('.', ',')


def main(spec_path, out):
    S = json.load(open(spec_path, encoding='utf-8'))
    w, l = S['w'], S['l']
    fig, ax = plt.subplots(figsize=(7.5, 7.5 * (l + 24) / (w + 34)))
    ax.add_patch(Rectangle((0, 0), w, l, fc='#2d6cdf22', ec='#1b4fa8', lw=1.5))
    for p in S.get('parts', []):
        ax.add_patch(Rectangle((p['x'], p['y'] - p['h'] + p.get('over', 0)), p['w'], p['h'], fc='#2ecc7133', ec='#27ae60', lw=1))
        ax.text(p['x'] + p['w'] / 2, p['y'] - p['h'] / 2 + p.get('over', 0), p['name'], ha='center', va='center', fontsize=8, color='#1e8449')
    E = S.get('edges', {})
    ax.text(w / 2, l + 7.5, 'TRÊN: ' + E.get('top', ''), ha='center', fontsize=10, weight='bold')
    ax.text(w / 2, -8.5, 'DƯỚI: ' + E.get('bottom', ''), ha='center', fontsize=10, weight='bold', va='top')
    if E.get('left'):
        ax.text(-9, l / 2, 'TRÁI: ' + E['left'], rotation=90, va='center', ha='center', fontsize=9, weight='bold')
    if E.get('right'):
        ax.text(w + 9, l / 2, 'PHẢI: ' + E['right'], rotation=90, va='center', ha='center', fontsize=9, weight='bold')
    dim(ax, (0, l), (w, l), 3.5, fmt(w), col='#1b4fa8')
    dim(ax, (w, 0), (w, l), 6.5, fmt(l), vertical=True, col='#1b4fa8')
    H = S.get('holes', [])
    for i, h in enumerate(H):
        ax.add_patch(Circle((h['x'], h['y']), h.get('d', 3) / 2, fc='white', ec='k', lw=1))
        ax.plot([h['x'] - 1.2, h['x'] + 1.2], [h['y'], h['y']], lw=0.4, c='k'); ax.plot([h['x'], h['x']], [h['y'] - 1.2, h['y'] + 1.2], lw=0.4, c='k')
        # tu mep gan nhat
        ex = (0, h['x']) if h['x'] <= w / 2 else (w, w - h['x'])
        ey = (0, h['y']) if h['y'] <= l / 2 else (l, l - h['y'])
        dim(ax, (ex[0], h['y']), (h['x'], h['y']), 0, '')
        ax.text((ex[0] + h['x']) / 2, h['y'] + 0.6, fmt(ex[1]), color='#c0392b', fontsize=8, ha='center')
        ax.annotate('', (h['x'], ey[0]), (h['x'], h['y']), arrowprops=dict(arrowstyle='<->', lw=0.6, color='#8e44ad'))
        ax.text(h['x'] + 0.5, (ey[0] + h['y']) / 2, fmt(ey[1]), color='#8e44ad', fontsize=8, va='center')
    # tam-tam
    xs = sorted({round(h['x'], 3) for h in H}); ys = sorted({round(h['y'], 3) for h in H})
    if len(xs) > 1:
        dim(ax, (xs[0], 0), (xs[-1], 0), -3.5, 'tâm–tâm ' + fmt(xs[-1] - xs[0]), col='#d35400')
    if len(ys) > 1:
        dim(ax, (0, ys[0]), (0, ys[-1]), -3.5, 'tâm–tâm\n' + fmt(ys[-1] - ys[0]), vertical=True, col='#d35400')
    ax.set_title(S.get('title', '') + '  (nhìn từ trên, mm)', fontsize=12)
    y = -13
    for n in S.get('notes', []):
        ax.text(-12, y, '• ' + n, fontsize=8.5, va='top'); y -= 2.6
    ax.set_xlim(-14, w + 16); ax.set_ylim(y - 1, l + 11)
    ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(out, dpi=150, bbox_inches='tight'); print('->', out)


if __name__ == '__main__':
    main(*sys.argv[1:3])
