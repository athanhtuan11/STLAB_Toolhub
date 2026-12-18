"""HUB CHUNG v0.2 (2026-12-16: 16x10 num, linh kien that - ESP32-D, RJ45 34x28, L9110S khay phang o khay, LM2596S tang mach). v0.1 (2026-12-09): Tuan chot: giu linh kien dang co -> chong 2 tang tren de 14x10 num
(111,8 x 79,8), nhu bo nao cap 1 v0.2:
  - KHAY (duoi, vay kep num): 2 cell 18650 doc X o nua truoc (BMS giua 2 cell), mach sac USB-C giua vach sau,
    2 cong RJ45 o 2 HONG (nua sau), khoang loa (goc truoc phai, lo thoat am o day) + khoang gyro (goc truoc trai).
  - TANG MACH (tren): 2 cong RJ45 vach SAU, DevKit ESP32-D (DevKitC V4 38 chan) nam up nua truoc (micro-USB ra vach trai),
    2 L9110S cam dung o giua, nut nguon LED vach phai. San dac 3,2 co ranh an go khay.
  - NAP: num; ma tran 5x5 goc truoc phai, nut Chay (phai) + Chon (trai). 3 vit tu mat duoi san tang mach.
Toa do: tam XY, z = 0 mep vay khay, -Y = mat truoc. Ra: stl-hub/ (huong in), asm-hub/ (vi tri lap + linh kien gia), hub.sc.
Thu vien he gach: ../../level-1-preschool/solidcraft/brick_lib.py (so chung brick-system.json). Skill: stlab-brick-block."""
import json, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'level-1-preschool', 'solidcraft'))
import trimesh
from brick_lib import load_system, Grid, Model, block_body, block_cap, Checks
from hub_parts import devkit_hold, charger_posts

def l9110_holes(LT):
    """Lo L9110S trong toa do tam bo: (a doc canh 29, b doc canh w) tu holes_edge [a_tu_canh_ngan, cach_canh_dai, ben]."""
    return [(a - LT['l'] / 2, s * (LT['w'] / 2 - e)) for a, e, s in LT['holes_edge']]


S = load_system()
P = json.load(open(os.path.join(HERE, 'hub-params.json'), encoding='utf-8'))
WSP = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))   # claude-workspace
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-hub', 'asm-hub', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
sc, tg, bl, bd, jk = S['screw'], S['tongue'], S['block'], S['rj45_board'], S['jack']
k = Checks()


# ---------------------------------------------------------------- cong RJ45 tren mat bat ky
def lmap(face, ix, iy, u, v):
    """(u doc vach, v vao trong tu mat trong vach) -> (x, y)."""
    return {'+y': (u, iy - v), '+x': (ix - v, u), '-x': (-ix + v, u), '-y': (u, -iy + v)}[face]


def lbox(m, B, op, face, ix, iy, u, v, z):
    (xa, ya), (xb, yb) = lmap(face, ix, iy, u[0], v[0]), lmap(face, ix, iy, u[1], v[1])
    m.box(B, op, (xa, xb), (ya, yb), z)


def port(m, B, face, u0, FLT, under, BT, ix, iy):
    """O dinh vi mach RJ45 34x28 (mep jack sat vach) tren go ke + khe U qua vach (va qua go tren). Giong rj45_pocket cap 1."""
    z_b = FLT + under
    bx = bd['w'] / 2 + bd['clear']
    by1 = bd['d'] + bd['clear']
    lg, rim = bd['ledge'], bd['rim']
    for a0, a1 in [(-bx, -bx + lg), (bx - lg, bx)]:
        lbox(m, B, "join", face, ix, iy, (u0 + a0, u0 + a1), (-0.05, by1), (FLT - 0.05, z_b))
    lbox(m, B, "join", face, ix, iy, (u0 - bx, u0 + bx), (by1 - lg, by1), (FLT - 0.05, z_b))
    top = z_b + bd['t']
    lbox(m, B, "join", face, ix, iy, (u0 - bx - rim, u0 - bx), (-0.05, by1 + rim), (FLT - 0.05, top))
    lbox(m, B, "join", face, ix, iy, (u0 + bx, u0 + bx + rim), (-0.05, by1 + rim), (FLT - 0.05, top))
    lbox(m, B, "join", face, ix, iy, (u0 - bx - rim, u0 + bx + rim), (by1, by1 + rim), (FLT - 0.05, top))
    sx = jk['w'] / 2 + jk['clear'] / 2
    lbox(m, B, "cut", face, ix, iy, (u0 - sx, u0 + sx), (-bl['wall'] - 0.1, 0.1), (top - jk['clear'], BT + tg['h'] + 0.1))
    return dict(face=face, u0=u0, z=z_b, top=top, jack_top=top + jk['h'], u=(u0 - bx - rim, u0 + bx + rim), v=by1 + rim)


def port_proxy(m, name, p, ix, iy):
    lbox(m, name, "new", p['face'], ix, iy, (p['u0'] - bd['w'] / 2, p['u0'] + bd['w'] / 2), (0, bd['d']), (p['z'], p['top']))
    lbox(m, name + 'j', "new", p['face'], ix, iy, (p['u0'] - jk['w'] / 2, p['u0'] + jk['w'] / 2), (-bd['jack_overhang'], jk['d']), (p['top'], p['jack_top']))
    return [name, name + 'j']


def port_checks(p, BT, tag):
    gap = BT - p['jack_top']
    k.ge('%s: khe tren jack' % tag, gap, 0.2)
    k.le('%s: khe tren jack (keo xop)' % tag, gap, jk['top_gap_max'])


def rect_of(p, ix, iy):
    """Hinh chu nhat XY (x0,x1,y0,y1) cua o mach cong (ca vanh)."""
    (xa, ya), (xb, yb) = lmap(p['face'], ix, iy, p['u'][0], -0.05), lmap(p['face'], ix, iy, p['u'][1], p['v'])
    return (min(xa, xb), max(xa, xb), min(ya, yb), max(ya, yb))


def rgap(a, b):
    """Khe giua 2 hinh chu nhat XY (am = chong)."""
    return max(b[0] - a[1], a[0] - b[1], b[2] - a[3], a[2] - b[3])


def circ_rect_gap(x, y, r, R):
    dx = max(R[0] - x, 0, x - R[1]); dy = max(R[2] - y, 0, y - R[3])
    return (math.hypot(dx, dy) if (dx or dy) else -min(x - R[0], R[1] - x, y - R[2], R[3] - y)) - r


# ================================================================ TANG MACH
def upper_body(m, B, plates, screws):
    H = plates * S['grid']['plate_h']
    FLT = S['skirt']['block_h'] + bl['floor_t']
    BT = H - bl['cap_t']
    ix, iy = g.hx - bl['wall'], g.hy - bl['wall']
    m.box(B, "new", (-g.hx, g.hx), (-g.hy, g.hy), (0, FLT))
    m.frame(B, "join", ix, iy, g.hx, g.hy, FLT - 0.05, BT)
    m.frame(B, "join", ix, iy, ix + tg['t'], iy + tg['t'], BT - 0.05, BT + tg['h'])
    m.frame(B, "cut", ix - tg['clear'], iy - tg['clear'], ix + tg['t'] + tg['clear'], iy + tg['t'] + tg['clear'], -0.1, tg['h'] + tg['clear'])
    seat = BT - (sc['len'] - (sc['tap_depth'] - 0.1))
    for x, y in screws:
        m.cyl(B, "join", sc['boss_od'], FLT - 0.05, BT, x, y)
        m.cyl(B, "cut", sc['head_bore'], -0.1, seat, x, y)
        m.cyl(B, "cut", sc['clear_d'], seat - 0.05, BT + 0.1, x, y)
    return dict(H=H, BT=BT, FLT=FLT, SKH=0.0, ix=ix, iy=iy, seat=seat, screws=[tuple(p) for p in screws],
                tube_wall_at_screw=(sc['boss_od'] - sc['head_bore']) / 2)


B = 'body'
ctx = upper_body(m, B, P['plates'], P['cap_screws'])
FLT, BT, ix, iy = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy']
bports = [port(m, B, '+y', x0, FLT, P['back_under'], BT, ix, iy) for x0 in P['back_ports_x0']]
for i, p in enumerate(bports):
    port_checks(p, BT, 'cong sau %d' % (i + 1))
bp_rects = [rect_of(p, ix, iy) for p in bports]
bp_y0 = min(r[2] for r in bp_rects)

# DevKit nua truoc, micro-USB sat vach trai
D = P['devkit']; c = D['clear']; lt = D['lip_t']
dx0 = -ix + D['usb_over'] + D['left_gap']; dx1 = dx0 + D['l'] + D['ant']
dy0 = -iy + lt + c + D['front_gap']; dy1 = dy0 + D['w'] + D.get('w_extra', 0.0)   # khay rong them (Tuan 2026-12-16)
pcb_z0 = FLT + D['pad'] + D['module_h']
m.box(B, "join", (dx0 + D['module_x'][0], dx0 + D['module_x'][1]), (dy0 + D['module_y'][0], dy0 + D['module_y'][1]), (FLT - 0.05, FLT + D['pad']))
lip_top = pcb_z0 + D['lip']
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy0 - c - lt, dy0 - c), (FLT - 0.05, lip_top))
m.box(B, "join", (dx0 - c - lt, dx1 + c + lt), (dy1 + c, dy1 + c + lt), (FLT - 0.05, lip_top))
m.box(B, "join", (dx1 + c, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (FLT - 0.05, lip_top))
uz = pcb_z0 - D['usb_h'] / 2                 # tam cong Type-C (bo up -> cong duoi PCB)
uyc = dy0 + D['w'] / 2
wz0, wz1 = uz - D['plug_h'] / 2 - D['plug_clear'], uz + D['plug_h'] / 2 + D['plug_clear']
m.box(B, "cut", (-g.hx - 0.1, dx0 - D['usb_over'] + 0.05), (uyc - D['plug_w'] / 2 - D['plug_clear'], uyc + D['plug_w'] / 2 + D['plug_clear']), (wz0, wz1))
k.ge('cua so Type-C: vien day vach con lai', wz0, 1.0)
devkit_hold(m, B, D, dx0, dx1, dy0, FLT, pcb_z0, k, 'ESP32-D', wall_x=-ix)   # Tuan 2026-12-16 vong 2: mo anten + 2 lay USB
dupont_top = pcb_z0 + D['t'] + D['dupont_h'] + D['wire_bend']
dev_rect = (dx0 - c - lt, dx1 + c + lt, dy0 - c - lt, dy1 + c + lt)
k.ge('DevKit vien truoc -> vach truoc', dev_rect[2] - (-iy), 0.0)
k.ge('dau micro-USB -> vach trai', dx0 - D['usb_over'] - (-ix), 0.3)
k.ge('micro-USB ho tren san', D['pad'] + D['module_h'] - D['usb_h'], 0.5)
k.ge('nut EN/BOOT duoi PCB cach san', D['pad'] + D['module_h'] - D['btn_h'], 0.3)
k.ge('Dupont + uon day duoi nap', BT - dupont_top, 0.5)

# LM2596S goc truoc phai tang mach (v0.2), canh dai 42 doc Y, 2 tru O6 lo O1,5 vit nhon
BK = P['buck']; bcx, bcy = BK['pos']; bc = 0.2
bhx, bhy = BK['w'] / 2 + bc, BK['l'] / 2 + bc
for x, y in BK['holes']:
    m.cyl(B, "join", BK['post_d'], FLT - 0.05, FLT + BK['post_h'], bcx + x, bcy + y)
    m.cyl(B, "cut", BK['post_hole_d'], FLT - 0.6, FLT + BK['post_h'] + 0.1, bcx + x, bcy + y)
for xa_, xb_ in ((bcx - bhx - 1.2, bcx - bhx), (bcx + bhx, bcx + bhx + 1.2)):
    m.box(B, "join", (xa_, xb_), (bcy - bhy + 9.0, bcy + bhy - 9.0), (FLT - 0.05, FLT + BK['post_h'] + BK['t'] + 0.6))
buck_rect = (bcx - bhx - 1.2, bcx + bhx + 1.2, bcy - bhy, bcy + bhy)
buck_top = FLT + BK['post_h'] + BK['h_total']
k.ge('LM2596S -> vien DevKit (x)', buck_rect[0] - dev_rect[1], 1.0)
k.ge('LM2596S -> vach truoc', buck_rect[2] - (-iy), 0.3)
for i, R in enumerate(bp_rects):
    k.ge('LM2596S -> o cong sau %d' % (i + 1), rgap(buck_rect, R), 0.5)
k.ge('LM2596S tru: day con duoi lo', 0.6, 0.5)
drv_rects = [buck_rect]                     # (ten cu) vat can tang mach ngoai DevKit + cong sau

# tru vit nap
for x, y in ctx['screws']:
    r = sc['boss_od'] / 2
    for i, R in enumerate(bp_rects):
        k.ge('tru vit nap (%g,%g) -> o cong sau %d' % (x, y, i + 1), circ_rect_gap(x, y, r, R), 0.5)
    k.ge('tru vit nap (%g,%g) -> LM2596S' % (x, y), circ_rect_gap(x, y, r, buck_rect), 0.5)
    k.ge('tru vit nap (%g,%g) -> DevKit' % (x, y), circ_rect_gap(x, y, r, dev_rect), 0.5)
    k.ge('tru vit nap (%g,%g) trong vach' % (x, y), min(ix - abs(x), iy - abs(y)) - r, -r)

# nut nguon vach phai
PW = P['power']
m.A("solid.cylinder", diameter=PW['d'], height=bl['wall'] + 0.4, base=[ix - 0.2, PW['y'], PW['z']], axis="X", operation="cut", targets=[B])
pw_rect = (ix - PW['body_len'], ix, PW['y'] - PW['body_d'] / 2, PW['y'] + PW['body_d'] / 2)
k.ge('nut nguon tren san', PW['z'] - PW['d'] / 2 - FLT, 1.0)
k.ge('nut nguon duoi go tren', BT - (PW['z'] + PW['d'] / 2), 1.5)
k.ge('than nut nguon -> DevKit (x)', pw_rect[0] - dev_rect[1], 1.0)
k.ge('than nut nguon -> LM2596S (x)', pw_rect[0] - buck_rect[1], 1.0)
k.ge('nut nguon -> vach truoc (y)', pw_rect[2] - (-iy), 1.0)
k.ge('oc nut nguon tren san', PW['z'] - PW['nut_d'] / 2 - FLT, 0.5)
k.ge('oc nut nguon duoi go tren', BT - (PW['z'] + PW['nut_d'] / 2), 1.0)
k.ge('oc nut nguon -> vach truoc', (PW['y'] - PW['nut_d'] / 2) - (-iy), 0.5)
k.ge('mat nut nguon trong vach phai (z)', min(PW['z'] - PW['face_d'] / 2, (BT + bl['cap_t']) - (PW['z'] + PW['face_d'] / 2)), 1.0)

# khe luon day + lo tu ren vit khay o mat duoi san
TS = P['tray_screws']
for x, y in TS:
    m.cyl(B, "cut", sc['tap_d'], -0.1, sc['tap_depth'], x, y)
WS = P['wire_slots']
ws_rects = [(x - w / 2, x + w / 2, y - h / 2, y + h / 2) for x, y, w, h in WS]
for R in ws_rects:
    m.box(B, "cut", (R[0], R[1]), (R[2], R[3]), (-0.1, FLT + 0.1))
for i, R in enumerate(ws_rects):
    k.ge('khe day %d -> ranh day (x)' % (i + 1), (ix - tg['clear']) - max(abs(R[0]), abs(R[1])), 1.0)
    for x, y in list(ctx['screws']) + [tuple(t) for t in TS]:
        k.ge('khe day %d -> vit (%g,%g)' % (i + 1, x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, R), 0.5)
    for j, Rb in enumerate(bp_rects):
        k.ge('khe day %d -> o cong sau %d' % (i + 1, j + 1), rgap(R, Rb), 0.5)
BFH = P.get('button_floor_hole')
for b in (P['buttons'] if BFH else []):
    m.cyl(B, "cut", BFH['d'], -0.1, FLT + 0.1, b['x'], b['y'])
    for x, y in list(ctx['screws']) + [tuple(t) for t in TS]:
        k.ge('lo san duoi nut %s -> vit (%g,%g)' % (b['name'], x, y), math.hypot(b['x'] - x, b['y'] - y) - BFH['d'] / 2 - sc['boss_od'] / 2, 0.5)
    k.ge('lo san duoi nut %s trong ranh day (x)' % b['name'], (ix - tg['clear']) - (abs(b['x']) + BFH['d'] / 2), 0.5)
    k.ge('than nut %s + uon day <= san + thong khay' % b['name'], (BT + 0.0) - b['body'][2] - 3.0 - (0 - BFH['dip']), 0.0)
dmin = min(math.hypot(a[0] - b[0], a[1] - b[1]) for a in ctx['screws'] for b in TS)
k.ge('bac dau vit nap -> lo tu ren khay (XY)', dmin - sc['head_bore'] / 2 - sc['tap_d'] / 2, 1.0)
k.ge('lo tu ren khay khong cham ranh day', min(min(ix - abs(x), iy - abs(y)) for x, y in TS) - tg['clear'] - sc['tap_d'] / 2, 1.0)

# ================================================================ NAP
MX, BTN = P['matrix'], P['buttons']
holes, pockets = [], []
mh = MX['hole'] / 2
for i in range(MX['n']):
    for j in range(MX['n']):
        cx = MX['x'] + (i - (MX['n'] - 1) / 2) * MX['pitch']; cy = MX['y'] + (j - (MX['n'] - 1) / 2) * MX['pitch']
        holes.append((cx - mh, cx + mh, cy - mh, cy + mh))
mx_half = (MX['n'] - 1) / 2 * MX['pitch'] + mh
mx_rect = (MX['x'] - MX['module'][0] / 2, MX['x'] + MX['module'][0] / 2, MX['y'] - MX['module'][1] / 2, MX['y'] + MX['module'][1] / 2)
for b in BTN:
    pockets.append((b['x'], b['y'], b['d'], bl['cap_t'] + 0.3))


def stud_skip(x, y):
    st = S['stud']['d'] / 2 + 0.8
    if abs(x - MX['x']) < mx_half + st and abs(y - MX['y']) < mx_half + st:
        return True
    return any(math.hypot(x - b['x'], y - b['y']) < b['d'] / 2 + st for b in BTN)


block_cap(m, 'cap', g, S, ctx, 0.0, holes=holes, stud_skip=stud_skip, pockets=pockets)
m.copy('cap', 'cap_asm', dz=BT)            # nap o vi tri lap = ban sao dich len (1 lenh, khong dung lai - 2026-12-18)
inner = (-ix + tg['clear'] + 1.0, ix - tg['clear'] - 1.0, -iy + tg['clear'] + 1.0, iy - tg['clear'] - 1.0)
k.ge('ma tran trong ranh nap', min(mx_rect[0] - inner[0], inner[1] - mx_rect[1], mx_rect[2] - inner[2], inner[3] - mx_rect[3]), 0.0)
k.ge('module ma tran -> DevKit (x)', mx_rect[0] - dev_rect[1], 0.5)
k.ge('module ma tran -> dinh LM2596S (z)', (BT - MX['module'][2]) - buck_top, 1.0)
k.ge('module ma tran -> than nut nguon (z)', (BT - MX['module'][2]) - (PW['z'] + PW['body_d'] / 2), 0.5)
btn_rects = []
for b in BTN:
    r = b['d'] / 2
    k.ge('lo nut %s trong ranh nap' % b['name'], min(b['x'] - r - inner[0], inner[1] - b['x'] - r, b['y'] - r - inner[2], inner[3] - b['y'] - r), 0.0)
    R = (b['x'] - b['body'][0] / 2, b['x'] + b['body'][0] / 2, b['y'] - b['body'][1] / 2, b['y'] + b['body'][1] / 2)
    btn_rects.append(R)
    zb = BT - b['body'][2]
    for nm, Rx in [('DevKit', dev_rect), ('ma tran', mx_rect)] + [('LM2596S', buck_rect)] + \
                  [('o cong sau %d' % (i + 1), r_) for i, r_ in enumerate(bp_rects)]:
        k.ge('than nut %s -> %s' % (b['name'], nm), rgap(R, Rx), 0.5)
    for x, y in ctx['screws']:
        k.ge('than nut %s -> tru vit (%g,%g)' % (b['name'], x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, R), 0.5)
    k.ge('than nut %s tren san' % b['name'], zb - FLT, 1.0)
k.ge('lo nut cach ma tran', min(circ_rect_gap(b['x'], b['y'], b['d'] / 2, (MX['x'] - mx_half, MX['x'] + mx_half, MX['y'] - mx_half, MX['y'] + mx_half)) for b in BTN), 3.0)

# ================================================================ KHAY
T = 'tray'
ctx_t = block_body(m, T, g, S, P['tray_plates'], screws=TS)
TFLT, TBT, tix, tiy = ctx_t['FLT'], ctx_t['BT'], ctx_t['ix'], ctx_t['iy']
sports = [port(m, T, f, P['side_port_u'], TFLT, P['side_under'], TBT, tix, tiy) for f in ('-x', '+x')]
for i, p in enumerate(sports):
    port_checks(p, TBT, 'cong hong %d' % (i + 1))
sp_rects = [rect_of(p, tix, tiy) for p in sports]

CE, SA, ES, BM, CH = P['cell'], P['saddle'], P['end_stop'], P['bms'], P['charger']
cr = (CE['d'] + CE['clear_d']) / 2
cys = [-tiy + CE['y_front_gap'] + cr, -tiy + CE['y_front_gap'] + 3 * cr]
zc = TFLT + CE['pad'] + cr
bay = CE['len'] + 2 * CE['end_allow'] + CE['bay_clear']
xa, xb = -bay / 2, bay / 2
y_cell_end = cys[1] + cr + 0.4
for x in (xa + SA['inset'], 0.0, xb - SA['inset']):
    m.box(T, "join", (x - SA['t'] / 2, x + SA['t'] / 2), (-tiy - 0.05, y_cell_end), (TFLT - 0.05, zc - SA['top_below_center']))
    for yc in cys:
        m.A("solid.cylinder", diameter=2 * cr, height=SA['t'] + 0.4, base=[x - SA['t'] / 2 - 0.2, yc, zc], axis="X", operation="cut", targets=[T])
for x0, x1 in ((xa - ES['t'], xa), (xb, xb + ES['t'])):
    m.box(T, "join", (x0, x1), (-tiy - 0.05, y_cell_end), (TFLT - 0.05, zc))
cell_rect = (xa - ES['t'], xb + ES['t'], -tiy, y_cell_end)
cl, rim = CH['clear'], CH['rim']
by1 = tiy - CH['usb_overhang']; by0 = by1 - CH['l'] - cl
frim = rim if CH.get('front_rim', True) else 0.0
bw = CH['w'] / 2 + cl
bz0 = TFLT + CH['under']; bz1 = bz0 + CH['t']
for x0, x1 in ((-bw, -bw + 1.5), (bw - 1.5, bw)):
    m.box(T, "join", (x0, x1), (by0, by1 + 0.05), (TFLT - 0.05, bz0))
for x0, x1 in ((-bw - rim, -bw), (bw, bw + rim)):
    m.box(T, "join", (x0, x1), (by0 - frim, tiy + 0.05), (TFLT - 0.05, bz1 + CH['rim_above']))
if frim:
    m.box(T, "join", (-bw - rim, bw + rim), (by0 - rim, by0), (TFLT - 0.05, bz1 + CH['rim_above']))
uz = bz1 + CH['usb_h'] / 2
m.box(T, "cut", (-CH['usb_open_w'] / 2, CH['usb_open_w'] / 2), (tiy - 0.1, g.hy + 0.1), (uz - CH['usb_open_h'] / 2, uz + CH['usb_open_h'] / 2))
charger_posts(m, T, CH, by0, TFLT, bz0, k)
ch_rect = (-bw - rim, bw + rim, by0 - frim, tiy)

# 2 L9110S KHAY PHANG o 2 goc truoc khay (v0.2): canh 29 doc Y, 4 go ke goc + 4 tru O5 lo O1,5 vit nhon, vanh 2 canh 29
LT = P['driver']['tray']; lc = LT['clear']
lhx, lhy = LT['w'] / 2 + lc, LT['l'] / 2 + lc            # w (22) doc X, l (29) doc Y
lzb = TFLT + LT['under']
drv_t_rects = []
for cx_, cy_ in LT['centers']:
    for sx_ in (-1, 1):
        for sy_ in (-1, 1):
            xa_, xb_ = sorted((cx_ + sx_ * lhx, cx_ + sx_ * (lhx - LT['pad'])))
            ya_, yb_ = sorted((cy_ + sy_ * lhy, cy_ + sy_ * (lhy - LT['pad'])))
            m.box(T, "join", (xa_, xb_), (ya_, yb_), (TFLT - 0.05, lzb))
    for ha_, hb_ in l9110_holes(LT):                                # bo xoay: canh 29 doc Y -> (x, y) = (b, a)
        m.cyl(T, "join", LT['post_d'], TFLT - 0.05, lzb, cx_ + hb_, cy_ + ha_)
        m.cyl(T, "cut", LT['post_hole_d'], TFLT - 0.3, lzb + 0.1, cx_ + hb_, cy_ + ha_)
    for xa_, xb_ in ((cx_ - lhx - LT['rim'], cx_ - lhx), (cx_ + lhx, cx_ + lhx + LT['rim'])):
        m.box(T, "join", (xa_, xb_), (cy_ - lhy, cy_ + lhy), (TFLT - 0.05, lzb + LT['t'] + LT['rim_above']))
    drv_t_rects.append((cx_ - lhx - LT['rim'], cx_ + lhx + LT['rim'], cy_ - lhy, cy_ + lhy))
drv_top = lzb + LT['t'] + (LT['h_total'] - LT['t'])
k.ge('L9110S duoi san tang mach (z)', TBT - drv_top, 3.0)

# lo thoat am o day khay duoi khoang loa (giua cac ong vay)
SP, SH = P['bays']['speaker'], P['sound_holes']
scx, scy = (SP['x'][0] + SP['x'][1]) / 2, (SP['y'][0] + SP['y'][1]) / 2
snd = []
for hx_ in g.sx:
    for hy_ in g.sy:
        if SP['x'][0] + 2 <= hx_ <= SP['x'][1] - 1 and SP['y'][0] + 1 <= hy_ <= SP['y'][1] - 1:
            m.cyl(T, "cut", SH['d'], -0.1, TFLT + 0.1, hx_, hy_)
            snd.append((hx_, hy_))
k.ge('so lo thoat am', len(snd), SH.get('min_n', 6))

# kiem khay
for i, R in enumerate(sp_rects):
    k.ge('o cong hong %d -> cell (y)' % (i + 1), rgap(R, cell_rect), 0.5)
    k.ge('o cong hong %d -> mach sac' % (i + 1), rgap(R, ch_rect), 0.5)
    k.ge('o cong hong %d trong vach sau' % (i + 1), tiy - R[3], 0.0)
    for x, y in TS:
        k.ge('o cong hong %d -> vit khay (%g,%g)' % (i + 1, x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, R), 0.5)
for nm, bay_ in (('loa', SP),):
    R = (bay_['x'][0], bay_['x'][1], bay_['y'][0], bay_['y'][1])
    k.ge('khoang %s -> cell' % nm, rgap(R, cell_rect), 0.3)
    k.ge('khoang %s trong vach' % nm, min(tix - max(abs(R[0]), abs(R[1])), tiy - max(abs(R[2]), abs(R[3]))), 0.3)
    for x, y in TS:
        k.ge('khoang %s -> vit khay (%g,%g)' % (nm, x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, R), 0.3)
    for i, Rp in enumerate(sp_rects):
        k.ge('khoang %s -> o cong hong %d' % (nm, i + 1), rgap(R, Rp), 0.3)
    k.ge('khoang %s duoi san tang mach' % nm, TBT - (TFLT + bay_['h']), 1.0)
for b in (P['buttons'] if BFH else []):
    zdip = TBT - BFH['dip']
    k.ge('day nut %s thong khay -> dinh khoang loa' % b['name'], zdip - (TFLT + SP['h']), 1.0)
    k.ge('day nut %s thong khay -> dinh mach cong hong' % b['name'], zdip - max(p['top'] for p in sports), 1.0)
    for p in sports:
        k.ge('day nut %s -> jack cong hong (y)' % b['name'], min(abs((p['u0'] - jk['w'] / 2) - (b['y'] + BFH['d'] / 2)), abs(b['y'] - BFH['d'] / 2 - (p['u0'] + jk['w'] / 2))), 1.0)
for x, y in TS:
    k.ge('vit khay (%g,%g) -> cell' % (x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, cell_rect), 0.3)
    k.ge('vit khay (%g,%g) -> mach sac' % (x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, ch_rect), 0.5)
for i, R in enumerate(drv_t_rects):
    k.ge('L9110S %d -> cell (x)' % (i + 1), rgap(R, cell_rect), 0.5)
    k.ge('L9110S %d: o bo trong vach (vanh ngoai nhap vach)' % (i + 1), min(tix - max(abs(R[0] + LT['rim']), abs(R[1] - LT['rim'])), tiy - max(abs(R[2]), abs(R[3]))), 0.2)
    for j, Rp in enumerate(sp_rects):
        k.ge('L9110S %d -> o cong hong %d' % (i + 1, j + 1), rgap(R, Rp), 0.5)
        Rt = (R[0], R[1], R[2], R[3] + LT.get('term_over', 0.0))          # cuc vit loi khoi mep bo (phia +Y)
        k.ge('L9110S %d cuc vit (loi) -> o cong hong %d' % (i + 1, j + 1), rgap(Rt, Rp), 0.5)
    k.ge('L9110S %d: cho day truoc hang chan (-> vach truoc)' % (i + 1), R[2] - (-tiy), LT.get('hdr_wire_gap', 0.0))
    for x, y in TS:
        k.ge('L9110S %d -> vit khay (%g,%g)' % (i + 1, x, y), circ_rect_gap(x, y, sc['boss_od'] / 2, R), 0.5)
    k.ge('L9110S %d -> khoang loa' % (i + 1), rgap(R, (SP['x'][0], SP['x'][1], SP['y'][0], SP['y'][1])), 0.3)
k.ge('cell -> vach truoc', (cys[0] - cr) - (-tiy), 0.2)
k.ge('go chan cell -> vach (x)', tix - (xb + ES['t']), 0.3)
k.ge('cell nam tren san (pad)', zc - cr - TFLT, 0.4)
k.ge('dinh cell -> san tang mach (cho xop)', TBT - (zc + CE['d'] / 2), P['foam_t'] - 0.2)
k.le('dinh cell -> san tang mach (xop ep)', TBT - (zc + CE['d'] / 2), P['foam_t'] + 0.5)
bms_z0 = zc + math.sqrt((CE['d'] / 2) ** 2 - (cr - BM['w'] / 2) ** 2)
k.ge('BMS -> san tang mach', TBT - (bms_z0 + BM['t']), 1.5)
k.ge('mach sac -> cell (y)', (by0 - frim) - y_cell_end, 0.4)
k.ge('linh kien sac -> san tang mach', TBT - (bz1 + CH['parts_h']), 1.0)
for i, R in enumerate(ws_rects):
    k.ge('khe day %d nam tren vung trong khay (khong tren cell)' % (i + 1), rgap(R, cell_rect), 0.3)

# ================================================================ linh kien gia
names_u = []
for i, p in enumerate(bports):
    names_u += port_proxy(m, 'x_bport%d' % i, p, ix, iy)
names_t = []
for i, p in enumerate(sports):
    names_t += port_proxy(m, 'x_sport%d' % i, p, tix, tiy)
m.box('x_devkit', "new", (dx0, dx0 + D['l']), (dy0, dy1), (pcb_z0, pcb_z0 + D['t']))
m.box('x_devkit', "join", (dx0 + 2, dx0 + D['l'] - 8), (dy0 + 1, dy0 + 3.5), (pcb_z0 + D['t'] - 0.05, dupont_top - D['wire_bend']))
m.box('x_devkit', "join", (dx0 + 2, dx0 + D['l'] - 8), (dy1 - 3.5, dy1 - 1), (pcb_z0 + D['t'] - 0.05, dupont_top - D['wire_bend']))
m.box('x_buck', "new", (bcx - BK['w'] / 2, bcx + BK['w'] / 2), (bcy - BK['l'] / 2, bcy + BK['l'] / 2), (FLT + BK['post_h'], FLT + BK['post_h'] + BK['t']))
m.box('x_buck', "join", (bcx - BK['w'] / 2 + 3, bcx + BK['w'] / 2 - 3), (bcy - BK['l'] / 2 + 3, bcy + BK['l'] / 2 - 3), (FLT + BK['post_h'] + BK['t'] - 0.05, buck_top))
for i, (cx_, cy_) in enumerate(LT['centers']):
    m.box('x_driver%d' % i, "new", (cx_ - LT['w'] / 2, cx_ + LT['w'] / 2), (cy_ - LT['l'] / 2, cy_ + LT['l'] / 2), (lzb, lzb + LT['t']))
    m.box('x_driver%d' % i, "join", (cx_ - LT['w'] / 2 + 3.5, cx_ + LT['w'] / 2 - 3.5), (cy_ - LT['l'] / 2 + 1, cy_ + LT['l'] / 2 - 1), (lzb + LT['t'] - 0.05, drv_top))
m.box('x_matrix', "new", (mx_rect[0], mx_rect[1]), (mx_rect[2], mx_rect[3]), (BT - MX['module'][2], BT - 0.1))
for b in BTN:
    m.box('x_btn_' + b['name'], "new", (b['x'] - b['body'][0] / 2, b['x'] + b['body'][0] / 2), (b['y'] - b['body'][1] / 2, b['y'] + b['body'][1] / 2), (BT - b['body'][2], BT - 0.1))
m.A("solid.cylinder", diameter=PW['body_d'], height=PW['body_len'], base=[ix - PW['body_len'], PW['y'], PW['z']], axis="X", operation="new_body", body_name='x_power')
for i, yc in enumerate(cys):
    m.A("solid.cylinder", diameter=CE['d'], height=CE['len'], base=[-CE['len'] / 2, yc, zc], axis="X", operation="new_body", body_name='x_cell%d' % i)
ymid = (cys[0] + cys[1]) / 2
m.box('x_bms', "new", (-BM['l'] / 2, BM['l'] / 2), (ymid - BM['w'] / 2, ymid + BM['w'] / 2), (bms_z0, bms_z0 + BM['t']))
m.box('x_charger', "new", (-CH['w'] / 2, CH['w'] / 2), (by0 + cl / 2, by1), (bz0, bz1))
m.box('x_charger', "join", (-CH['w'] / 2 + 2, CH['w'] / 2 - 2), (by0 + 2, by1 - 6), (bz1 - 0.05, bz1 + CH['parts_h']))
for nm, bay_ in (('x_speaker', SP),):
    m.box(nm, "new", (bay_['x'][0] + 0.5, bay_['x'][1] - 0.5), (bay_['y'][0] + 0.5, bay_['y'][1] - 0.5), (TFLT + 0.1, TFLT + bay_['h']))

if '--checks-only' in sys.argv:              # chi kiem giai tich (vai giay), khong dung SolidCraft
    bad = [s for ok, s in k.items if not ok]
    for ok, s in k.items:
        if not ok or '-v' in sys.argv:
            print('  %s %s' % ('PASS' if ok else 'FAIL', s))
    print('HUB v0.2 CHECKS-ONLY %s (%d loi / %d muc)' % ('PASS' if not bad else 'FAIL', len(bad), len(k.items)))
    sys.exit(1 if bad else 0)
STL = {'tray': 'hub-tray', 'body': 'hub-body', 'cap': 'hub-cap'}
for n, f in STL.items():
    m.export(n, os.path.join(STLD, f + '.stl'))
ASM_T = {'tray': 'tray', 'x_cell0': 'x-cell-a', 'x_cell1': 'x-cell-b', 'x_bms': 'x-bms', 'x_charger': 'x-charger',
         'x_speaker': 'x-speaker-bay', 'x_driver0': 'x-driver-l9110s-a', 'x_driver1': 'x-driver-l9110s-b'}
ASM_T.update({n: n.replace('_', '-') for n in names_t})
ASM_U = {'body': 'body', 'cap_asm': 'cap', 'x_devkit': 'x-devkit-esp32', 'x_buck': 'x-buck-lm2596s',
         'x_matrix': 'x-matrix', 'x_power': 'x-power-button'}
ASM_U.update({'x_btn_' + b['name']: 'x-button-' + b['name'] for b in BTN})
ASM_U.update({n: n.replace('_', '-') for n in names_u})
TMP = os.path.join(BUILD, 'hub-asm-tmp')
os.makedirs(TMP, exist_ok=True)
for f in os.listdir(TMP):
    os.remove(os.path.join(TMP, f))
# STL cu khong con trong ban dung (vd. x-gyro-bay) -> chuyen vao backup, khong de gate va cham doc nham (2026-12-16)
import shutil, datetime
keep = set(ASM_T.values()) | set(ASM_U.values())
stale = [f for f in os.listdir(ASMD) if f.endswith('.stl') and f[:-4] not in keep]
if stale:
    bdir = os.path.join(WSP, 'backup', datetime.date.today().strftime('%Y%m%d') + '-hub-stale-asm')
    os.makedirs(bdir, exist_ok=True)
    for f in stale:
        shutil.move(os.path.join(ASMD, f), os.path.join(bdir, f))
    print('  chuyen %d STL cu vao %s: %s' % (len(stale), bdir, ', '.join(stale)))
for n, f in ASM_T.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))
for n, f in ASM_U.items():
    m.export(n, os.path.join(TMP, f + '.stl'))

kt = Checks()
kt.block_common(S, g, ctx_t)
k.items += [(ok, 'khay: ' + s) for ok, s in kt.items if 'jack' not in s and 'RJ45' not in s]
ku = Checks()
ku.block_common(S, g, ctx)
k.items += [(ok, 'tang mach: ' + s) for ok, s in ku.items]

bodies = m.run(os.path.join(BUILD, 'hub.json'), os.path.join(HERE, 'hub.sc'), os.path.join(BUILD, 'hub-result.json'))
Z = TBT
for f in os.listdir(TMP):
    mesh = trimesh.load(os.path.join(TMP, f))
    mesh.apply_translation([0, 0, Z])
    mesh.export(os.path.join(ASMD, f))
# Va cham moi cap = the tich GIAO KHOI (tools/print/scripts/collide.py, manifold3d, ~3 s) - 2026-12-16 thay trimesh.contains
# (~10 ph, dinh RAM 8 GB, 2 lan het RAM). Da kiem: dich L9110S 1,5 -> 60 mm3, devkit -6 z -> 2330 mm3.
import subprocess
VPY = os.path.join(WSP, 'tools', 'model-study', '.venv', 'Scripts', 'python.exe')
CJ = os.path.join(BUILD, 'collide.json')
subprocess.run([VPY, os.path.join(WSP, 'tools', 'print', 'scripts', 'collide.py'), ASMD, '--solids', 'tray,body,cap',
                '--pairs', 'tray:body,cap:body', '--json', CJ], check=True, stdout=subprocess.DEVNULL)
VN = {'tray': 'khay', 'body': 'tang mach', 'cap': 'nap'}
for key, r in sorted(json.load(open(CJ)).items()):
    a, b = key.split('|')
    if 'vol' in r:
        k.le('%s xuyen %s (mm3 giao)' % (VN.get(a, a), VN[b]), r['vol'], 0.01)
    else:
        k.le('%s xuyen %s (diem, luoi khong kin)' % (VN.get(a, a), VN[b]), r['points'], 0)
col = S['colors']
json.dump({'hub-tray.stl': col[P['color']], 'hub-body.stl': col[P['color']], 'hub-cap.stl': col['cap']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = k.report(bodies)
print('HUB v0.2 %s (%d loi) %dx%d num, %.1f x %.1f x %.1f mm (khay %.1f + tang mach %.1f)' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, 2 * g.hx, 2 * g.hy, TBT + ctx['H'], TBT, ctx['H']))
sys.exit(1 if nf else 0)
