"""Bo gach/tam co ban he STLab - brick_lib + brick-system.json (so chung) + bricks-params.json (danh sach).
In DUNG (num len), khong support (noc la cau giua ong/gan). Ra: stl-bricks/<ten>.stl + colors.json, bricks.sc.
Tam de (kind "base"): tam phang day 'base_t' + num, KHONG vay/ong (chi gan len, khong gan xuong) - dung rieng baseplate.sc
(gach 16x16 day du ~800 phep boolean lam SolidCraft treo > 20 phut, 4,7 GB RAM)."""
import json, os, sys
from brick_lib import HERE, load_system, Grid, Model, brick, add_studs, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'bricks-params.json'), encoding='utf-8'))
STLD, BUILD = os.path.join(HERE, 'stl-bricks'), os.path.join(HERE, 'build')
os.makedirs(STLD, exist_ok=True); os.makedirs(BUILD, exist_ok=True)
m, mb, c = Model(), Model(), Checks()
bricks = [p for p in P['parts'] if p.get('kind') != 'base']
bases = [p for p in P['parts'] if p.get('kind') == 'base']
for p in bricks:
    g = Grid(S, p['nx'], p['ny'])
    r = brick(m, p['name'], g, S, p['plates'])
    m.export(p['name'], os.path.join(STLD, p['name'] + '.stl'))
    skirt = r['H'] - S['brick']['roof_t']
    c.ge('%s: vay sau hon num' % p['name'], skirt, S['stud']['h'] + 0.2)
for p in bases:
    g = Grid(S, p['nx'], p['ny'])
    mb.box(p['name'], "new", (-g.hx, g.hx), (-g.hy, g.hy), (0, p['base_t']))
    add_studs(mb, p['name'], g, S, p['base_t'])
    mb.export(p['name'], os.path.join(STLD, p['name'] + '.stl'))
    c.ge('%s: vua ban in A1 (256)' % p['name'], 256 - 2 * g.hx, 20.0)
    c.ge('%s: day tam' % p['name'], p['base_t'], 1.2)
bodies = m.run(os.path.join(BUILD, 'bricks.json'), os.path.join(HERE, 'bricks.sc'), os.path.join(BUILD, 'bricks-result.json'))
if bases:
    bodies += mb.run(os.path.join(BUILD, 'baseplate.json'), os.path.join(HERE, 'baseplate.sc'), os.path.join(BUILD, 'baseplate-result.json'))
json.dump({p['name'] + '.stl': P['test_color'] for p in P['parts']}, open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('BRICKS %s (%d loi) %d chi tiet' % ('PASS' if nf == 0 else 'FAIL', nf, len(P['parts'])))
sys.exit(1 if nf else 0)
