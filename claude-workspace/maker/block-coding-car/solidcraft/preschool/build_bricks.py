"""Bo gach/tam co ban he STLab - brick_lib + brick-system.json (so chung) + bricks-params.json (danh sach).
In DUNG (num len), khong support (noc la cau giua ong/gan). Ra: stl-bricks/<ten>.stl + colors.json, bricks.sc."""
import json, os, sys
from brick_lib import HERE, load_system, Grid, Model, brick, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'bricks-params.json'), encoding='utf-8'))
STLD, BUILD = os.path.join(HERE, 'stl-bricks'), os.path.join(HERE, 'build')
os.makedirs(STLD, exist_ok=True); os.makedirs(BUILD, exist_ok=True)
m, c = Model(), Checks()
for p in P['parts']:
    g = Grid(S, p['nx'], p['ny'])
    r = brick(m, p['name'], g, S, p['plates'])
    m.export(p['name'], os.path.join(STLD, p['name'] + '.stl'))
    skirt = r['H'] - S['brick']['roof_t']
    c.ge('%s: vay sau hon num' % p['name'], skirt, S['stud']['h'] + 0.2)
bodies = m.run(os.path.join(BUILD, 'bricks.json'), os.path.join(HERE, 'bricks.sc'), os.path.join(BUILD, 'bricks-result.json'))
json.dump({p['name'] + '.stl': P['test_color'] for p in P['parts']}, open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('BRICKS %s (%d loi) %d chi tiet' % ('PASS' if nf == 0 else 'FAIL', nf, len(P['parts'])))
sys.exit(1 if nf else 0)
