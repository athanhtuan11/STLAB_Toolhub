"""Khoi bo nao v0.2 (NHAP 2026-12-06) - pin NAM TRONG bo nao (Tuan: nhu WeDo 2.0, cho gon), chong 2 tang tren de 10x10 num.
  - KHAY PIN (duoi, vay kep num): 2 cell 18650 nam doc X o nua truoc tren 3 goi do + go chan 2 dau, BMS 10x45x2 trong ranh
    giua 2 cell, mach sac USB-C 2S nam doc Y o nua sau (cong qua vach sau). 4 vit M2.5x6 tu day khay an vao san tang mach.
  - TANG MACH (tren): giu nguyen bo tri v0.1 - 2 mach RJ45 mat truoc, DevKit ESP32-S3 nam ngua, L9110S cam dung vach sau.
    Day = san dac 3,2 co ranh an go khay; lo luon day pin; cua so cong tac nguon vach sau (NHAP).
  - NAP: num tren; 2 vit M2.5x6 bat tu MAT DUOI san tang mach (thao khay moi thay).
Ra: stl-brain/ (huong in), asm-brain/ (vi tri lap + linh kien gia), brain-block.sc. Skill: stlab-brick-block."""
import json, os, sys, math
import trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'brain-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-brain', 'asm-brain', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
sc, tg, bl = S['screw'], S['tongue'], S['block']


def upper_body(m, B, g, plates, screws, gaps):
    """Than tang mach: san dac 3,2 (= FLT khoi thuong -> so ben trong giu nhu v0.1), ranh day an go khay, vach, go tren, tru vit nap tu duoi."""
    H = plates * S['grid']['plate_h']
    FLT = S['skirt']['block_h'] + bl['floor_t']
    BT = H - bl['cap_t']
    ix, iy = g.hx - bl['wall'], g.hy - bl['wall']
    m.box(B, "new", (-g.hx, g.hx), (-g.hy, g.hy), (0, FLT))
    m.frame(B, "join", ix, iy, g.hx, g.hy, FLT - 0.05, BT)
    m.frame(B, "join", ix, iy, ix + tg['t'], iy + tg['t'], BT - 0.05, BT + tg['h'], gap_front=gaps)
    m.frame(B, "cut", ix - tg['clear'], iy - tg['clear'], ix + tg['t'] + tg['clear'], iy + tg['t'] + tg['clear'], -0.1, tg['h'] + tg['clear'])
    seat = BT - (sc['len'] - (sc['tap_depth'] - 0.1))
    for x, y in screws:
        m.cyl(B, "join", sc['boss_od'], FLT - 0.05, BT, x, y)
        m.cyl(B, "cut", sc['head_bore'], -0.1, seat, x, y)
        m.cyl(B, "cut", sc['clear_d'], seat - 0.05, BT + 0.1, x, y)
    return dict(H=H, BT=BT, FLT=FLT, SKH=0.0, ix=ix, iy=iy, seat=seat, screws=[tuple(p) for p in screws],
                tube_wall_at_screw=(sc['boss_od'] - sc['head_bore']) / 2)


# ================================================================ TANG MACH (giu so v0.1)
B = 'body'
ctx = upper_body(m, B, g, P['plates'], P['cap_screws'], [jack_gap(S, x) for x in P['ports_x0']])
for x0 in P['ports_x0']:
    rj45_pocket(m, B, ctx, S, under=P['rj45_under'], x0=x0)
FLT, BT, ix, iy, wall = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy'], bl['wall']

D = P['devkit']
dx0 = D['x_left']; dx1 = dx0 + D['l'] + D['ant']
dy0 = ctx['board_y1'] + D['y_gap_board']; dy1 = dy0 + D['w']
c = D['clear']; lt = D['lip_t']
pcb_z0 = FLT + D['pad'] + D['module_h']
m.box(B, "join", (dx0 + D['module_x'][0], dx0 + D['module_x'][1]), (dy0 + D['module_y'][0], dy0 + D['module_y'][1]), (FLT - 0.05, FLT + D['pad']))
lip_top = pcb_z0 + D['lip']
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy0 - c - lt, dy0 - c), (FLT - 0.05, lip_top))
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy1 + c, dy1 + c + lt), (FLT - 0.05, lip_top))
m.box(B, "join", (dx1 + c, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (FLT - 0.05, lip_top))
win = D['usb_window']
m.box(B, "cut", (-g.hx - 0.1, -ix + 0.1), (dy0 - c, dy1 + c), (FLT, FLT + win['h']))
pins_top = pcb_z0 + D['t'] + D['hdr_h'] + D['pin_h']
dupont_top = pcb_z0 + D['t'] + D['dupont_h'] + D['wire_bend']

DR = P['driver']
pcb_y1 = iy - DR['back_gap']; pcb_y0 = pcb_y1 - DR['t']
sx = DR['l'] / 2 + 0.2
for s in (-1, 1):
    xa, xb = sorted((s * (sx - DR['slot_depth']), s * (sx + DR['rib'])))
    m.box(B, "join", (xa, xb), (pcb_y0 - DR['slot'] / 2 - DR['rib'] + DR['t'] / 2, pcb_y0 + DR['t'] / 2 - DR['slot'] / 2), (FLT - 0.05, FLT + DR['h']))
    m.box(B, "join", (xa, xb), (pcb_y0 + DR['t'] / 2 + DR['slot'] / 2, pcb_y0 + DR['t'] / 2 + DR['slot'] / 2 + DR['rib']), (FLT - 0.05, FLT + DR['h']))
drv_front = pcb_y0 - DR['comp_t']

TS = P['tray_screws']
for x, y in TS:                                           # lo tu ren cho vit khay o mat duoi san
    m.cyl(B, "cut", sc['tap_d'], -0.1, sc['tap_depth'], x, y)
WH, SW = P['wire_hole'], P['switch']
m.cyl(B, "cut", WH['d'], -0.1, FLT + 0.1, WH['x'], WH['y'])
m.box(B, "cut", (SW['x'] - SW['w'] / 2, SW['x'] + SW['w'] / 2), (iy - 0.1, g.hy + 0.1), (SW['z'] - SW['h'] / 2, SW['z'] + SW['h'] / 2))   # vach sau

for name, z0 in (('cap', 0.0), ('cap_asm', BT)):
    block_cap(m, name, g, S, ctx, z0)

# ================================================================ KHAY PIN
T = 'tray'
ctx_t = block_body(m, T, g, S, P['tray_plates'], screws=TS)
TFLT, TBT, tix, tiy = ctx_t['FLT'], ctx_t['BT'], ctx_t['ix'], ctx_t['iy']
CE, SA, ES, BM, CH = P['cell'], P['saddle'], P['end_stop'], P['bms'], P['charger']
cr = (CE['d'] + CE['clear_d']) / 2
cys = [-tiy + CE['y_front_gap'] + cr, -tiy + CE['y_front_gap'] + 3 * cr]      # tam 2 cell (y)
zc = TFLT + CE['pad'] + cr
bay = CE['len'] + 2 * CE['end_allow'] + CE['bay_clear']
xa, xb = -bay / 2, bay / 2
y_cell_end = cys[1] + cr                                  # mep sau vung cell = tiep tuyen o cell (goi/go chan chi toi day; goi giua = chan truoc mach sac)
for x in (xa + SA['inset'], 0.0, xb - SA['inset']):
    m.box(T, "join", (x - SA['t'] / 2, x + SA['t'] / 2), (-tiy - 0.05, y_cell_end), (TFLT - 0.05, zc - SA['top_below_center']))
    for yc in cys:
        m.A("solid.cylinder", diameter=2 * cr, height=SA['t'] + 0.4, base=[x - SA['t'] / 2 - 0.2, yc, zc], axis="X", operation="cut", targets=[T])
for x0, x1 in ((xa - ES['t'], xa), (xb, xb + ES['t'])):
    m.box(T, "join", (x0, x1), (-tiy - 0.05, y_cell_end), (TFLT - 0.05, zc))
cl, rim = CH['clear'], CH['rim']                          # mach sac nam doc Y, cong USB-C qua vach sau +Y
by1 = tiy - CH['usb_overhang']
by0 = by1 - CH['l'] - cl
bw = CH['w'] / 2 + cl
bz0 = TFLT + CH['under']; bz1 = bz0 + CH['t']
for x0, x1 in ((-bw, -bw + 1.5), (bw - 1.5, bw)):
    m.box(T, "join", (x0, x1), (by0, by1 + 0.05), (TFLT - 0.05, bz0))
for x0, x1 in ((-bw - rim, -bw), (bw, bw + rim)):      # 2 vanh ben; KHONG vanh truoc (bo 35,6 dai) - goi do cell giua chan truoc, vach sau chan sau
    m.box(T, "join", (x0, x1), (by0, tiy + 0.05), (TFLT - 0.05, bz1 + CH['rim_above']))
uz = bz1 + CH['usb_h'] / 2
m.box(T, "cut", (-CH['usb_open_w'] / 2, CH['usb_open_w'] / 2), (tiy - 0.1, g.hy + 0.1), (uz - CH['usb_open_h'] / 2, uz + CH['usb_open_h'] / 2))

# ================================================================ linh kien gia (toa do lap: khay z 0, tang mach z TBT)
Z = TBT
names = rj45_proxies(m, ctx, S)
m.box('x_devkit', "new", (dx0, dx0 + D['l']), (dy0, dy1), (pcb_z0, pcb_z0 + D['t']))
m.box('x_driver', "new", (-DR['l'] / 2, DR['l'] / 2), (drv_front, pcb_y1), (FLT + 0.2, FLT + DR['h']))
for i, yc in enumerate(cys):
    m.A("solid.cylinder", diameter=CE['d'], height=CE['len'], base=[-CE['len'] / 2, yc, zc], axis="X", operation="new_body", body_name='x_cell%d' % i)
ymid = (cys[0] + cys[1]) / 2
bms_z0 = zc + math.sqrt((CE['d'] / 2) ** 2 - (cr - BM['w'] / 2) ** 2)
m.box('x_bms', "new", (-BM['l'] / 2, BM['l'] / 2), (ymid - BM['w'] / 2, ymid + BM['w'] / 2), (bms_z0, bms_z0 + BM['t']))
m.box('x_charger', "new", (-CH['w'] / 2, CH['w'] / 2), (by0 + cl / 2, by1), (bz0, bz1))
m.box('x_charger', "join", (-CH['w'] / 2 + 2, CH['w'] / 2 - 2), (by0 + 2, by1 - 6), (bz1 - 0.05, bz1 + CH['parts_h']))
m.box('x_usbc', "new", (-4.5, 4.5), (tiy - 7.5 + CH['usb_overhang'], tiy + CH['usb_overhang'] - 0.05), (bz1, bz1 + CH['usb_h']))
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_capscrew%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for i, (x, y) in enumerate(TS):
    m.cyl('x_trayscrew%d' % i, "new", 2.5, ctx_t['seat'], ctx_t['seat'] + sc['len'], x, y)

STL = {'tray': 'brain-tray', 'body': 'brain-body', 'cap': 'brain-cap'}
for n, f in STL.items():
    m.export(n, os.path.join(STLD, f + '.stl'))
ASM_T = {'tray': 'tray', 'x_cell0': 'x-cell-a', 'x_cell1': 'x-cell-b', 'x_bms': 'x-bms', 'x_charger': 'x-charger', 'x_usbc': 'x-usbc'}
ASM_T.update({'x_trayscrew%d' % i: 'x-screw-tray-%d' % i for i in range(len(TS))})
ASM_U = {'body': 'body', 'cap_asm': 'cap', 'x_devkit': 'x-devkit-esp32s3', 'x_driver': 'x-driver-l9110s'}
ASM_U.update({'x_capscrew%d' % i: 'x-screw-cap-%d' % i for i in range(len(ctx['screws']))})
ASM_U.update({n: n.replace('_', '-').replace('x-board', 'x-board-rj45-').replace('x-jack', 'x-jack-rj45-').rstrip('-') for n in names})
TMP = os.path.join(BUILD, 'brain-asm-tmp')
os.makedirs(TMP, exist_ok=True)
for n, f in ASM_T.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))
for n, f in ASM_U.items():
    m.export(n, os.path.join(TMP, f + '.stl'))

# ================================================================ kiem
k = Checks()
k.block_common(S, g, ctx)                                 # tang mach + nap
kt = Checks()
kt.block_common(S, g, ctx_t)                              # khay -> san tang mach (dong vai nap)
k.items += [(ok, 'khay: ' + s) for ok, s in kt.items]
# tang mach (nhu v0.1)
k.ge('vien DevKit -> vanh bo RJ45 (y)', (dy0 - c - lt) - ctx['board_y1'], 0.0)
k.ge('dau micro-USB -> vach trai', dx0 - D['usb_over'] - (-ix), 0.3)
k.ge('micro-USB ho tren san', D['pad'] + D['module_h'] - D['usb_h'], 0.5)
k.ge('vien anten -> vach phai', ix - (dx1 + c + lt), 0.5)
k.ge('vien DevKit sau -> driver', drv_front - (dy1 + c + lt), 1.0)
k.ge('Dupont + uon day duoi nap', BT - dupont_top, 0.5)
k.ge('driver duoi nap', BT - (FLT + DR['h']), 1.0)
k.ge('tru vit nap -> driver (x)', (abs(ctx['screws'][0][0]) - sc['boss_od'] / 2) - (sx + DR['rib']), 0.5)
k.ge('tru vit nap -> vien DevKit (y)', (ctx['screws'][0][1] - sc['boss_od'] / 2) - (dy1 + c + lt), 0.5)
k.ge('tru vit nap -> vach sau (y, trong)', iy - (ctx['screws'][0][1] + sc['boss_od'] / 2), -sc['boss_od'])
dmin = min(math.hypot(a[0] - b[0], a[1] - b[1]) for a in ctx['screws'] for b in TS)
k.ge('bac dau vit nap -> lo tu ren khay (XY)', dmin - sc['head_bore'] / 2 - sc['tap_d'] / 2, 1.0)
k.ge('lo tu ren khay khong cham ranh day (x)', (ix - tg['clear']) - (max(abs(x) for x, _ in TS) + sc['tap_d'] / 2), 1.0)
k.ge('lo day -> tru vit nap', min(math.hypot(WH['x'] - x, WH['y'] - y) for x, y in ctx['screws']) - sc['boss_od'] / 2 - WH['d'] / 2, 0.5)
k.ge('lo day -> lo vit khay', min(math.hypot(WH['x'] - x, WH['y'] - y) for x, y in TS) - sc['tap_d'] / 2 - WH['d'] / 2, 1.0)
k.ge('lo day -> driver (x)', WH['x'] - WH['d'] / 2 - (sx + DR['rib']), 0.5)
k.ge('lo day -> vien DevKit (y)', WH['y'] - WH['d'] / 2 - (dy1 + c + lt), 0.5)
k.ge('cua so cong tac -> tru vit nap (x)', (SW['x'] - SW['w'] / 2) - (ctx['screws'][1][0] + sc['boss_od'] / 2), 1.0)
k.ge('cua so cong tac -> vach phai (x)', ix - (SW['x'] + SW['w'] / 2), 0.5)
k.ge('cua so cong tac -> driver (x)', (SW['x'] - SW['w'] / 2) - (sx + DR['rib']), 3.0)
k.ge('cua so cong tac tren san', SW['z'] - SW['h'] / 2 - FLT, 1.0)
# khay pin
k.ge('khay: cell -> vach truoc (y)', (cys[0] - cr) - (-tiy), 0.2)
k.ge('khay: cell -> tru vit khay (y)', (min(y for _, y in TS) - sc['boss_od'] / 2) - y_cell_end, 0.3)
k.ge('khay: go chan -> vach (x)', tix - (xb + ES['t']), 0.3)
k.ge('khay: cell nam tren san (pad)', zc - cr - TFLT, 0.4)
k.ge('khay: dinh cell -> san tang mach (cho xop)', TBT - (zc + CE['d'] / 2), P['foam_t'] - 0.2)
k.le('khay: dinh cell -> san tang mach (xop ep)', TBT - (zc + CE['d'] / 2), P['foam_t'] + 0.5)
k.ge('khay: BMS -> san tang mach (day + moi han)', TBT - (bms_z0 + BM['t']), 1.5)
k.le('khay: BMS dai <= khoang cell', BM['l'], bay - 2)
k.ge('khay: mach sac -> goi giua/cell (y)', by0 - y_cell_end, 0.3)
k.le('khay: goi giua chan truoc mach sac (x)', SA['t'] / 2, bw)
k.ge('khay: goi giua cao toi mep bo sac (z)', zc - SA['top_below_center'] - bz1, 0.5)
k.ge('khay: mach sac -> tru vit khay (x)', (min(abs(x) for x, _ in TS) - sc['boss_od'] / 2) - (bw + rim), 0.5)
k.ge('khay: linh kien sac -> san tang mach', TBT - (bz1 + CH['parts_h']), 1.0)
k.ge('khay: mieng USB tren san', uz - CH['usb_open_h'] / 2 - TFLT, 0.5)
k.ge('khay: mieng USB duoi go khay', TBT - (uz + CH['usb_open_h'] / 2), 1.0)
k.ge('khay: lo day tren vung trong (khong tren tru vit/sac)', min(math.hypot(WH['x'] - x, WH['y'] - y) for x, y in TS) - sc['boss_od'] / 2 - WH['d'] / 2, 0.5)

if '--checks-only' in sys.argv:                           # chi kiem so (vai giay, khong SolidCraft) - truoc commit van chay gate day du
    nf = k.report([])
    print('BRAIN-BLOCK v0.2 CHECKS-ONLY %s (%d loi) - chua kiem hinh that (closed, va cham)' % ('PASS' if nf == 0 else 'FAIL', nf))
    sys.exit(1 if nf else 0)
bodies = m.run(os.path.join(BUILD, 'brain-block.json'), os.path.join(HERE, 'brain-block.sc'), os.path.join(BUILD, 'brain-result.json'))
for f in os.listdir(TMP):                                 # tang mach + nap len vi tri lap tren khay
    mesh = trimesh.load(os.path.join(TMP, f))
    mesh.apply_translation([0, 0, Z])
    mesh.export(os.path.join(ASMD, f))
tray_m = trimesh.load(os.path.join(ASMD, 'tray.stl'))
body_m = trimesh.load(os.path.join(ASMD, 'body.stl'))
# Va cham nhanh (2026-12-12, thay contains 80k diem ~5 ph): linh kien gia la hop/tru -> kiem giai tich.
#  (a) diem mat khay nam TRONG hinh linh kien (bat moi cat nhau mot phan);
#  (b) 300 diem linh kien contains khay (bat linh kien chim han trong vat lieu);
#  (c) voi tang mach: chi diem co z >= day tang mach moi co the nam trong no -> loc z (chinh xac, khong xap xi).
EPS = 0.02
def in_box(p, b):
    (x0, x1), (y0, y1), (z0, z1) = b
    return (p[:, 0] > x0 + EPS) & (p[:, 0] < x1 - EPS) & (p[:, 1] > y0 + EPS) & (p[:, 1] < y1 - EPS) & (p[:, 2] > z0 + EPS) & (p[:, 2] < z1 - EPS)
def in_cylx(p, x0, x1, yc, zc, r):
    return (p[:, 0] > x0 + EPS) & (p[:, 0] < x1 - EPS) & ((p[:, 1] - yc) ** 2 + (p[:, 2] - zc) ** 2 < (r - EPS) ** 2)
PRIM = {'x-cell-a': [lambda p: in_cylx(p, -CE['len'] / 2, CE['len'] / 2, cys[0], zc, CE['d'] / 2)],
        'x-cell-b': [lambda p: in_cylx(p, -CE['len'] / 2, CE['len'] / 2, cys[1], zc, CE['d'] / 2)],
        'x-bms': [lambda p: in_box(p, ((-BM['l'] / 2, BM['l'] / 2), (ymid - BM['w'] / 2, ymid + BM['w'] / 2), (bms_z0, bms_z0 + BM['t'])))],
        'x-charger': [lambda p: in_box(p, ((-CH['w'] / 2, CH['w'] / 2), (by0 + cl / 2, by1), (bz0, bz1))),
                      lambda p: in_box(p, ((-CH['w'] / 2 + 2, CH['w'] / 2 - 2), (by0 + 2, by1 - 6), (bz1 - 0.05, bz1 + CH['parts_h'])))],
        'x-usbc': [lambda p: in_box(p, ((-4.5, 4.5), (tiy - 7.5 + CH['usb_overhang'], tiy + CH['usb_overhang'] - 0.05), (bz1, bz1 + CH['usb_h'])))]}
tray_pts = tray_m.sample(200000)
for f, prims in PRIM.items():
    hit = sum(int(fn(tray_pts).sum()) for fn in prims)
    pts = trimesh.load(os.path.join(ASMD, f + '.stl')).sample(300)
    k.le('%s xuyen khay (diem mat khay trong linh kien + linh kien chim)' % f, hit + int(tray_m.contains(pts).sum()), 0)
    hi = trimesh.load(os.path.join(ASMD, f + '.stl')).sample(6000)
    hi = hi[hi[:, 2] >= Z - 0.01]
    k.le('%s xuyen tang mach (diem)' % f, int(body_m.contains(hi).sum()) if len(hi) else 0, 0)
tp = tray_m.sample(20000)
tp = tp[tp[:, 2] >= Z - 0.01]
k.le('khay xuyen tang mach (diem, %d diem z >= day tang mach)' % len(tp), int(body_m.contains(tp).sum()) if len(tp) else 0, 0)
json.dump({'brain-tray.stl': S['colors'][P['color']], 'brain-body.stl': S['colors'][P['color']], 'brain-cap.stl': S['colors']['cap']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = k.report(bodies)
print('BRAIN-BLOCK v0.2 %s (%d loi) %dx%d num, cao %.1f = khay %.1f + tang mach %.1f (%.1f x %.1f mm)' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, TBT + ctx['H'], TBT, ctx['H'], 2 * g.hx, 2 * g.hy))
sys.exit(1 if nf else 0)
