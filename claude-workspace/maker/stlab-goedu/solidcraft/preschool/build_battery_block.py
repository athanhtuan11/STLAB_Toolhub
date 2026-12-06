"""Khoi pin v0 (NHAP 2026-12-06) - STLab GoEdu cap 0 (mau giao). brick_lib + brick-system.json + battery-block-params.json.
14x6 num, cao 9 tam: 2 cell 18650 nam doc X tren 3 goi do + go chan 2 dau (2S1P, noi la niken han diem),
BMS JH-886108 (10 x 45 x 2) trong ranh giua 2 cell, mach sac USB-C 2S o dau +X (o dinh vi, cong qua vach +X),
day XH2.54 2P ra qua khe mo tren vach +Y + 2 coc quan day. Nap dan xop 3 mm ep cell. 3 vit M2.5x6 tu day.
KHONG co jack RJ45 (pin khong dung RJ45 - chong cam nham 7,4 V vao cong khoi).
Ra: stl-battery/, asm-battery/, battery-block.sc. Skill: stlab-brick-block."""
import json, os, sys, math
import numpy as np, trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'battery-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-battery', 'asm-battery', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'])
FLT, BT, H, ix, iy = ctx['FLT'], ctx['BT'], ctx['H'], ctx['ix'], ctx['iy']
sc, tg = S['screw'], S['tongue']
CE, SA, ES, BM, CH, W = P['cell'], P['saddle'], P['end_stop'], P['bms'], P['charger'], P['wire']

# ---- khoang cell: 2 cell doc X, tam y = +-(r + 0,2)
cr = (CE['d'] + CE['clear_d']) / 2                       # ban kinh lo goi
cy = cr                                                  # tam cell y (2 cell cach nhau 0,4)
zc = FLT + CE['pad'] + cr                                # tam cell z
boss_r = sc['boss_od'] / 2
xa = P['screws'][0][0] + boss_r + 0.4 + ES['t']          # dau -X khoang cell (sau go chan)
bay = CE['len'] + 2 * CE['end_allow'] + CE['bay_clear']
xb = xa + bay
for x in (xa + SA['inset'], (xa + xb) / 2, xb - SA['inset']):          # 3 goi do
    m.box(B, "join", (x - SA['t'] / 2, x + SA['t'] / 2), (-iy - 0.05, iy + 0.05), (FLT - 0.05, zc - SA['top_below_center']))
    for s in (-1, 1):
        m.A("solid.cylinder", diameter=2 * cr, height=SA['t'] + 0.4, base=[x - SA['t'] / 2 - 0.2, s * cy, zc], axis="X",
            operation="cut", targets=[B])
for x0, x1 in ((xa - ES['t'], xa), (xb, xb + ES['t'])):                # go chan 2 dau, cao toi tam cell
    m.box(B, "join", (x0, x1), (-iy - 0.05, iy + 0.05), (FLT - 0.05, zc))

# ---- mach sac: o dinh vi o dau +X, cong USB-C qua vach +X
cl, rim = CH['clear'], CH['rim']
bx1 = ix - CH['usb_overhang'] + 0.0                      # mep +X bo (dau cam USB lo khoi mep bo usb_overhang, ti vach trong)
bx0 = bx1 - CH['l'] - cl
bw = CH['w'] / 2 + cl
bz0 = FLT + CH['under']
bz1 = bz0 + CH['t']
for y0, y1 in ((-bw, -bw + 1.5), (bw - 1.5, bw)):                    # 2 go ke duoi mep bo
    m.box(B, "join", (bx0, bx1 + 0.05), (y0, y1), (FLT - 0.05, bz0))
for y0, y1 in ((-bw - rim, -bw), (bw, bw + rim)):                    # vanh 2 ben
    m.box(B, "join", (bx0 - rim, ix + 0.05), (y0, y1), (FLT - 0.05, bz1 + CH['rim_above']))
m.box(B, "join", (bx0 - rim, bx0), (-bw - rim, bw + rim), (FLT - 0.05, bz1 + CH['rim_above']))   # vanh sau
uz = bz1 + CH['usb_h'] / 2                               # tam cong USB-C (gia dinh cong nam tren mat bo - TODO)
m.box(B, "cut", (ix - 0.1, g.hx + 0.1), (-CH['usb_open_w'] / 2, CH['usb_open_w'] / 2),
      (uz - CH['usb_open_h'] / 2, uz + CH['usb_open_h'] / 2))

# ---- day ra: khe mo tren vach +Y + 2 coc quan day
nx0, nx1 = W['notch_x'] - W['notch_w'] / 2, W['notch_x'] + W['notch_w'] / 2
m.box(B, "cut", (nx0, nx1), (iy - 0.1, g.hy + 0.1), (BT - W['notch_depth'], BT + tg['h'] + 0.1))
for x, y in W['posts']:
    m.cyl(B, "join", W['post_d'], FLT - 0.05, BT - 1.5, x, y)

for name, z0 in (('cap', 0.0), ('cap_asm', BT)):
    block_cap(m, name, g, S, ctx, z0)

# ---- linh kien gia
for i, s in enumerate((-1, 1)):
    m.A("solid.cylinder", diameter=CE['d'], height=CE['len'], base=[xa + CE['end_allow'] + CE['bay_clear'] / 2, s * cy, zc],
        axis="X", operation="new_body", body_name='x_cell%d' % i)
bms_z0 = zc + math.sqrt((CE['d'] / 2) ** 2 - (cy - BM['w'] / 2) ** 2)   # bo BMS ti len 2 cell o mep y = +-w/2
bx_m = (xa + xb) / 2
m.box('x_bms', "new", (bx_m - BM['l'] / 2, bx_m + BM['l'] / 2), (-BM['w'] / 2, BM['w'] / 2), (bms_z0, bms_z0 + BM['t']))
m.box('x_charger', "new", (bx0 + cl / 2, bx1), (-CH['w'] / 2, CH['w'] / 2), (bz0, bz1))
m.box('x_charger', "join", (bx0 + 2, bx1 - 6), (-CH['w'] / 2 + 2, CH['w'] / 2 - 2), (bz1 - 0.05, bz1 + CH['parts_h']))
m.box('x_usbc', "new", (ix - 7.5 + CH['usb_overhang'], ix + CH['usb_overhang'] - 0.05), (-4.5, 4.5), (bz1, bz1 + CH['usb_h']))
m.box('x_foam', "new", (xa + 2, xb - 2), (-iy + 1, iy - 1), (BT - P['foam_t'], BT - 0.05))
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)

for n, f in (('body', 'battery-body'), ('cap', 'battery-cap')):
    m.export(n, os.path.join(STLD, f + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_cell0': 'x-cell-a', 'x_cell1': 'x-cell-b', 'x_bms': 'x-bms', 'x_charger': 'x-charger',
       'x_usbc': 'x-usbc', 'x_foam': 'x-foam', 'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b', 'x_screw2': 'x-screw-m2-5x6-c'}
for n, f in ASM.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))

# ---- kiem
c = Checks()
c.block_common(S, g, ctx)
c.ge('khoang cell -> tru vit -X (x)', (xa - ES['t']) - (P['screws'][0][0] + boss_r), 0.3)
c.ge('cell -> vach ben (y)', iy - (cy + cr), 0.5)
c.ge('cell nam tren san (pad)', zc - cr - FLT, 0.4)
c.ge('dinh cell -> nap (cho xop)', BT - (zc + CE['d'] / 2), P['foam_t'] - 0.2)
c.le('dinh cell -> nap (xop ep)', BT - (zc + CE['d'] / 2), P['foam_t'] + 0.5)
c.ge('BMS -> nap (day + moi han)', BT - (bms_z0 + BM['t']), 1.5)
c.le('BMS dai <= khoang cell', BM['l'], bay - 2)
c.ge('goi do giu cell (cao duoi tam)', zc - SA['top_below_center'] - (zc - cr), 5.0)
c.ge('go chan -X -> mach sac (x)', bx0 - rim - (xb + ES['t']), 0.0)
c.ge('mach sac -> tru vit +X (y)', (abs(P['screws'][1][1]) - boss_r) - (bw + rim), 0.3)
c.ge('coc day -> tru vit (min)', min(math.hypot(x - sx, y - sy) for x, y in W['posts'] for sx, sy in ctx['screws'][1:]) - boss_r - W['post_d'] / 2, 0.5)
c.ge('coc day -> vanh mach sac (y)', min(y for _, y in W['posts']) - W['post_d'] / 2 - (bw + rim), 0.5)
c.ge('coc day -> vach (y)', iy - (max(y for _, y in W['posts']) + W['post_d'] / 2), 1.5)
c.ge('khe day ngoai khoang cell (x)', nx0 - (xb + ES['t']), 0.0)
c.ge('mieng USB tren san', uz - CH['usb_open_h'] / 2 - FLT, 0.5)
c.ge('mieng USB duoi nap', BT - (uz + CH['usb_open_h'] / 2), 1.0)
c.ge('mieng USB -> tru vit (y)', (abs(P['screws'][1][1]) - boss_r) - CH['usb_open_w'] / 2, 0.5)
c.ge('linh kien mach sac -> nap', BT - (bz1 + CH['parts_h']), 1.0)

bodies = m.run(os.path.join(BUILD, 'battery-block.json'), os.path.join(HERE, 'battery-block.sc'), os.path.join(BUILD, 'battery-result.json'))
body_m, cap_m = trimesh.load(os.path.join(ASMD, 'body.stl')), trimesh.load(os.path.join(ASMD, 'cap.stl'))
for f in ('x-cell-a', 'x-cell-b', 'x-bms', 'x-charger', 'x-usbc'):
    pts = trimesh.load(os.path.join(ASMD, f + '.stl')).sample(6000)
    c.le('%s xuyen than (diem)' % f, int(body_m.contains(pts).sum()), 0)
    c.le('%s xuyen nap (diem)' % f, int(cap_m.contains(pts).sum()), 0)
json.dump({'battery-body.stl': S['colors'][P['color']], 'battery-cap.stl': S['colors']['cap']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('BATTERY-BLOCK %s (%d loi) %dx%d num, cao %.1f = %.1f x %.1f x %.1f mm, tam cell z %.1f, khoang cell x %.1f..%.1f' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, H, 2 * g.hx, 2 * g.hy, H, zc, xa, xb))
sys.exit(1 if nf else 0)
