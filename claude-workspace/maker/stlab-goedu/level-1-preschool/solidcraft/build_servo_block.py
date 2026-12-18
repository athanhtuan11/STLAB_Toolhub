"""Khoi servo v0.1 (NHAP 2026-12-04) - STLab GoEdu cap 0 (mau giao). brick_lib + brick-system.json + servo-block-params.json.
6x8 num, cao 8 tam: mach RJ45 nua truoc; servo PG001/PG002 nam ngang nua sau, truc spline o x = 0; tai servo bat vit vao 2 tru
tu san (tru phia day cap co vom), nap de len tai (khe 0,2) va khoet lo cho dinh vo; dia xoay O30 co 8 num, lo con an truc spline
(so arm servo da in that), vit horn tu tren. Ra: stl-servo/, asm-servo/ (+ servo that tu STL chinh hang), servo-block.sc."""
import json, os, sys
import numpy as np, trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'servo-block-params.json'), encoding='utf-8'))
WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-servo', 'asm-servo', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S)

sv, cl = P['servo'], P['clear']
cx = -sv['spline_dx']                       # tam than servo (truc o x = 0)
ys = P['servo_y']
zs = ctx['BT'] - P['tab_cap_gap'] - sv['tab_top']          # day servo
z_tab = zs + sv['tab_bot']
bx0, bx1 = cx - sv['body_l'] / 2, cx + sv['body_l'] / 2
tx0, tx1 = cx - sv['tab_l'] / 2, cx + sv['tab_l'] / 2
holes = [cx - sv['tab_hole_dx'], cx + sv['tab_hole_dx']]
TP = P['tab_pillar']
pw = 4.0                                    # nua be ngang tru (theo y)
pillars = [(-ctx['ix'] - 0.05, bx0 - cl), (bx1 + cl, tx1 + 0.3)]
for (x0, x1), hx in zip(pillars, holes):
    m.box(B, "join", (x0, x1), (ys - pw, ys + pw), (ctx['FLT'] - 0.05, z_tab))
    m.cyl(B, "cut", TP['pilot_d'], z_tab - TP['pilot_depth'], z_tab + 0.1, hx, ys)
cs = sv['cable_side']                        # vom cho day cap servo qua tru phia +x
x0, x1 = pillars[1 if cs > 0 else 0]
m.box(B, "cut", (x0 - 0.1, x1 + 0.1), (ys - TP['cable_arch_w'] / 2, ys + TP['cable_arch_w'] / 2), (ctx['FLT'], ctx['FLT'] + TP['cable_arch_h']))

hole = (bx0 - cl - 0.1, bx1 + cl + 0.1, ys - sv['body_w'] / 2 - cl - 0.1, ys + sv['body_w'] / 2 + cl + 0.1)
rs = S['stud']['d'] / 2 + 0.6
skip = lambda x, y: (hole[0] - rs < x < hole[1] + rs) and (hole[2] - rs < y < hole[3] + rs)
block_cap(m, 'cap', g, S, ctx, 0.0, holes=[hole], stud_skip=skip)
m.copy('cap', 'cap_asm', dz=ctx['BT'])            # nap o vi tri lap = ban sao dich len (1 lenh, khong dung lai - 2026-12-18)

D = P['disc']                                 # dia xoay: in phang num len, lo con tu day
spl_top = zs + sv['spline_top']
disc_z = spl_top - D['bore']['depth'] + 0.1
disc_t = D['bore']['depth'] + D['top_t']
st = S['stud']
dstuds = [(x, y) for x in (-8, 0, 8) for y in (-8, 0, 8) if (x, y) != (0, 0)]


def disc(name, z0, x0=0.0, y0=0.0):
    bo = D['bore']
    m.cyl(name, "new", D['d'], z0, z0 + disc_t, x0, y0)
    for x, y in dstuds:
        m.cyl(name, "join", st['d'], z0 + disc_t - 0.1, z0 + disc_t + st['h'], x0 + x, y0 + y)
    m.cyl(name, "cut", bo['d_mouth'], z0 - 0.1, z0 + bo['z_lead'], x0, y0)
    m.A("solid.cone", base=[x0, y0, z0 + bo['z_lead'] - 0.01], axis="Z", height=bo['depth'] - bo['z_lead'] + 0.01,
        radius=bo['d_mouth'] / 2, top_radius=bo['d_deep'] / 2, operation="cut", targets=[name])
    m.cyl(name, "cut", D['screw_d'], z0 + bo['depth'] - 0.05, z0 + disc_t + 0.1, x0, y0)
    m.cyl(name, "cut", D['screw_cb_d'], z0 + disc_t - D['screw_cb_depth'], z0 + disc_t + 0.1, x0, y0)


disc('disc', 0.0)
m.copy('disc', 'disc_asm', dy=ys, dz=disc_z)     # = disc(.., disc_z, 0, ys): ban sao dich (2026-12-18)

rj45_proxies(m, ctx, S)
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for n in ('body', 'cap', 'disc'):
    m.export(n, os.path.join(STLD, 'servo-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'disc_asm': 'disc', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n, f in ASM.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))

c = Checks()
c.block_common(S, g, ctx)
c.ge('servo -> vanh bo RJ45 (y)', (ys - sv['body_w'] / 2 - cl) - ctx['board_y1'], 0.5)
c.ge('servo -> tru vit nap (y)', (ctx['screws'][0][1] - sc['boss_od'] / 2) - (ys + sv['body_w'] / 2 + cl), 0.5)
c.ge('day servo tren san', zs - ctx['FLT'], 0.2)
c.ge('tai servo -> vach (x)', ctx['ix'] - max(abs(tx0), abs(tx1)), 0.2)
c.ge('lo vit tai trong tru (le trong)', min(holes[0] - pillars[0][0], pillars[0][1] - holes[0], holes[1] - pillars[1][0], pillars[1][1] - holes[1]) - TP['pilot_d'] / 2, 0.8)
c.ge('vom day cap duoi lo moi vit', (z_tab - TP['pilot_depth']) - (ctx['FLT'] + TP['cable_arch_h']), 0.0)
c.ge('day cap servo lot vom (z)', ctx['FLT'] + TP['cable_arch_h'] - (zs + sv['cable_z'][1]), 1.0)
c.ge('dinh vo nho qua nap', zs + sv['case_top'] - ctx['BT'], 0.0)
c.ge('dia -> dinh thap banh rang', disc_z - (zs + sv['tower_top']), D['gap_tower'])
c.ge('dia -> dinh num nap', disc_z - (ctx['H'] + st['h']), 1.0)
c.ge('truc an vao lo con', spl_top - disc_z, 2.4)
c.ge('num dia trong dia', D['d'] / 2 - (8 * 2 ** 0.5 + st['d'] / 2), 0.8)
c.ge('dia trong mat khoi (y)', g.hy - (ys + D['d'] / 2), 0.0)
c.ge('lo nap -> vach (y sau)', ctx['iy'] - hole[3], 2.0)

bodies = m.run(os.path.join(BUILD, 'servo-block.json'), os.path.join(HERE, 'servo-block.sc'), os.path.join(BUILD, 'servo-result.json'))
sm = trimesh.load(os.path.join(WS, sv['stl']))      # servo that (STL chinh hang, nam nguoc: truc o zmin) -> vi tri lap
bb = sm.bounds
sm.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
b2 = sm.bounds
sm.apply_translation([cx - (bb[0, 0] + sv['tab_l'] / 2), ys - (b2[0, 1] + b2[1, 1]) / 2, zs - b2[0, 2]])   # tam tai = tam than; day cap o +x
sm = sm.slice_plane([cx + sv['tab_l'] / 2 + 1.0, 0, 0], [-1, 0, 0])   # bo doan day cap cung cua STL (day that mem, uon ve phia mach)
sm.export(os.path.join(ASMD, 'x-servo-pg001.stl'))
json.dump({'servo-body.stl': S['colors'][P['color']], 'servo-cap.stl': S['colors']['cap'], 'servo-disc.stl': S['colors']['brain']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('SERVO-BLOCK %s (%d loi) %dx%d num, cao %.1f, dia tren mat %.1f' % ('PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H'], disc_z + disc_t + st['h']))
sys.exit(1 if nf else 0)
