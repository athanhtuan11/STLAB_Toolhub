"""BAN IN THU LAP (fit test) linh kien bo nao cap 1 - chi KHUNG BAO dat lot long thiet bi that, cat bo moi phan khac (Tuan 2026-12-12).
So lay THANG tu brick-system.json + brain-block-params.json (giong CAD that) -> thu dat thi CAD dat.
Mau thu (moi cai 1 than rieng, slicer tu xep 1 ban, profile 0.28mm Extra Draft):
  fit-rj45     o mach RJ45 ra chan 33x27: go ke 2,5 + vanh + vach truoc co khe U cho jack (thu: bo lot o, jack lot khe, cao jack)
  fit-charger  o mach sac CN3302 35,6x17: 2 go ke + 2 vanh ben + vach sau co mieng USB-C + coc chan truoc khe 0,4
  fit-l9110    2 suon ranh 1,8 sau 1,5 cach nhau 28 + 0,4 (cam dung L9110S) - cat cao 10
  fit-devkit   dem module 0,4 + vien 1,2 cao 2 quanh DevKitC-1 (ben trai mo cho micro-USB)
  fit-cells    2 goi do + 2 go chan dau cho 2 cell (khoang dai 65,3 + la niken), BMS dat ranh giua
  fit-tongue-a / fit-tongue-b  goc khay (go 1,0 x 1,5) + goc san tang mach (ranh +0,2) - thu mong khay <-> tang mach / than <-> nap
Ra: stl-fit-brain/*.stl. Lenh: python build_fit_test_brain.py  roi slice.py print/print-preschool-fit-brain.yaml"""
import json, os, sys
from brick_lib import HERE, load_system, Model, rj45_pocket, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'brain-block-params.json'), encoding='utf-8'))
OUT, BUILD = os.path.join(HERE, 'stl-fit-brain'), os.path.join(HERE, 'build')
for d in (OUT, BUILD):
    os.makedirs(d, exist_ok=True)
m, k = Model(), Checks()
FL = 1.2                                   # san mau thu (mong cho nhanh)
W = S['block']['wall']
bodies = []

# ---------------------------------------------------------------- RJ45 (dung chinh rj45_pocket cua thu vien)
B = 'fit_rj45'; bd, j = S['rj45_board'], S['jack']
bx = bd['w'] / 2 + bd['clear']; ix = bx + bd['rim']; iy = 14.0
jack_top = FL + bd['under'] + bd['t'] + j['h']
BT = jack_top + 0.8                         # vach truoc toi tren jack (khoi that: nap)
by1 = -iy + bd['d'] + bd['clear'] + bd['rim']
m.box(B, "new", (-ix, ix), (-iy - W, by1), (0, FL))
m.box(B, "join", (-ix, ix), (-iy - W, -iy), (FL - 0.05, BT))
ctx = dict(FLT=FL, ix=ix, iy=iy, BT=BT - S['tongue']['h'])
rj45_pocket(m, B, ctx, S)
k.ge('rj45: khe tren jack (mau thu)', BT - ctx['jack_top'], 0.2)
bodies.append(B)

# ---------------------------------------------------------------- mach sac
B = 'fit_charger'; CH = P['charger']; cl, rim = CH['clear'], CH['rim']
tiy = 20.0
by1 = tiy - CH['usb_overhang']; by0 = by1 - CH['l'] - cl; bw = CH['w'] / 2 + cl
bz0 = FL + CH['under']; bz1 = bz0 + CH['t']; uz = bz1 + CH['usb_h'] / 2
top = uz + CH['usb_open_h'] / 2 + 1.5
m.box(B, "new", (-bw - rim, bw + rim), (by0 - 3.4, tiy + W), (0, FL))
m.box(B, "join", (-bw - rim, bw + rim), (tiy, tiy + W), (FL - 0.05, top))                 # vach sau
for x0, x1 in ((-bw, -bw + 1.5), (bw - 1.5, bw)):                                            # go ke
    m.box(B, "join", (x0, x1), (by0, by1 + 0.05), (FL - 0.05, bz0))
for x0, x1 in ((-bw - rim, -bw), (bw, bw + rim)):                                            # vanh ben
    m.box(B, "join", (x0, x1), (by0, tiy + 0.05), (FL - 0.05, bz1 + CH['rim_above']))
m.box(B, "join", (-1.5, 1.5), (by0 - 0.4 - 3.0, by0 - 0.4), (FL - 0.05, bz1 + 3.0))          # coc = goi cell giua (khe 0,4)
m.box(B, "cut", (-CH['usb_open_w'] / 2, CH['usb_open_w'] / 2), (tiy - 0.1, tiy + W + 0.1), (uz - CH['usb_open_h'] / 2, uz + CH['usb_open_h'] / 2))
k.ge('sac: mieng USB tren san', uz - CH['usb_open_h'] / 2 - FL, 0.5)
bodies.append(B)

# ---------------------------------------------------------------- L9110S (ranh cam dung, cat cao 10)
B = 'fit_l9110'; DR = P['driver']; H = 10.0
sx = DR['l'] / 2 + 0.2
m.box(B, "new", (-sx - DR['rib'], sx + DR['rib']), (-DR['slot'] / 2 - DR['rib'], DR['slot'] / 2 + DR['rib']), (0, FL))
for s in (-1, 1):
    xa, xb = sorted((s * (sx - DR['slot_depth']), s * (sx + DR['rib'])))
    m.box(B, "join", (xa, xb), (-DR['slot'] / 2 - DR['rib'], -DR['slot'] / 2), (FL - 0.05, FL + H))
    m.box(B, "join", (xa, xb), (DR['slot'] / 2, DR['slot'] / 2 + DR['rib']), (FL - 0.05, FL + H))
m.box(B, "cut", (-sx + DR['slot_depth'] + 2, sx - DR['slot_depth'] - 2), (-DR['slot'] / 2 - DR['rib'] - 0.1, DR['slot'] / 2 + DR['rib'] + 0.1), (-0.1, FL + 0.1))  # khoet san giua
bodies.append(B)

# ---------------------------------------------------------------- DevKitC-1 (nam ngua)
B = 'fit_devkit'; D = P['devkit']; c, lt = D['clear'], D['lip_t']
dx0, dx1 = 0.0, D['l'] + D['ant']; dy0, dy1 = 0.0, D['w']
pcb_z0 = FL + D['pad'] + D['module_h']; lip_top = pcb_z0 + D['lip']
m.box(B, "new", (dx0 - c - 1.0, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (0, FL))
m.box(B, "join", (dx0 + D['module_x'][0], dx0 + D['module_x'][1]), (dy0 + D['module_y'][0], dy0 + D['module_y'][1]), (FL - 0.05, FL + D['pad']))
m.box(B, "join", (dx0 - c - 1.0, dx1 + c + lt), (dy0 - c - lt, dy0 - c), (FL - 0.05, lip_top))
m.box(B, "join", (dx0 - c - 1.0, dx1 + c + lt), (dy1 + c, dy1 + c + lt), (FL - 0.05, lip_top))
m.box(B, "join", (dx1 + c, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (FL - 0.05, lip_top))
m.box(B, "cut", (dx0 + 6, dx0 + D['module_x'][0] - 4), (dy0 + 4, dy1 - 4), (-0.1, FL + 0.1))     # khoet san duoi header
bodies.append(B)

# ---------------------------------------------------------------- 2 cell + BMS
B = 'fit_cells'; CE, SA, ES = P['cell'], P['saddle'], P['end_stop']
cr = (CE['d'] + CE['clear_d']) / 2
cys = [CE['y_front_gap'] + cr, CE['y_front_gap'] + 3 * cr]; yend = cys[1] + cr
zc = FL + CE['pad'] + cr
bay = CE['len'] + 2 * CE['end_allow'] + CE['bay_clear']; xa, xb = -bay / 2, bay / 2
for y0, y1 in ((0, 3.0), (yend - 3.0, yend)):                                                # 2 day noi doc (thay san)
    m.box(B, "new" if y0 == 0 else "join", (xa - ES['t'], xb + ES['t']), (y0, y1), (0, FL))
for x in (xa + SA['inset'], xb - SA['inset']):
    m.box(B, "join", (x - SA['t'] / 2, x + SA['t'] / 2), (0, yend), (0, zc - SA['top_below_center']))
    for yc in cys:
        m.A("solid.cylinder", diameter=2 * cr, height=SA['t'] + 0.4, base=[x - SA['t'] / 2 - 0.2, yc, zc], axis="X", operation="cut", targets=[B])
for x0, x1 in ((xa - ES['t'], xa), (xb, xb + ES['t'])):
    m.box(B, "join", (x0, x1), (0, yend), (0, zc))
k.ge('cell: day goi > san', zc - SA['top_below_center'] - FL, 1.0)
bodies.append(B)

# ---------------------------------------------------------------- go - ranh (goc 30x30)
tg = S['tongue']; o = 15.0; i = o - W
m.box('fit_tongue_a', "new", (-o, o), (-o, o), (0, FL))          # san truoc: frame "new" sinh 4 than roi -> go lo lung
m.frame('fit_tongue_a', "join", i, i, o, o, FL - 0.05, 6.0)
m.frame('fit_tongue_a', "join", i, i, i + tg['t'], i + tg['t'], 5.95, 6.0 + tg['h'])
m.box('fit_tongue_b', "new", (-o, o), (-o, o), (0, 3.2))
m.frame('fit_tongue_b', "cut", i - tg['clear'], i - tg['clear'], i + tg['t'] + tg['clear'], i + tg['t'] + tg['clear'], -0.1, tg['h'] + tg['clear'])
bodies += ['fit_tongue_a', 'fit_tongue_b']

for b in bodies:
    m.export(b, os.path.join(OUT, b.replace('_', '-') + '.stl'))
res = m.run(os.path.join(BUILD, 'fit-brain.json'), os.path.join(HERE, 'fit-test-brain.sc'), os.path.join(BUILD, 'fit-brain-result.json'))
json.dump({b.replace('_', '-') + '.stl': S['colors'][P['color']] for b in bodies}, open(os.path.join(OUT, 'colors.json'), 'w'), indent=1)
nf = k.report(res)
print('FIT-TEST-BRAIN %s (%d loi) %d mau thu' % ('PASS' if nf == 0 else 'FAIL', nf, len(bodies)))
sys.exit(1 if nf else 0)
