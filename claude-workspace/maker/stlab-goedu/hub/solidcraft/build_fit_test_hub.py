"""BAN IN THU LAP linh kien HUB CHUNG (Tuan 2026-12-15: "xuat ban in thu nhung linh kien chua thu") - chi KHUNG BAO dat lot
long thiet bi that, cat bo moi phan khac. Lam lai tu ban thu bo nao cap 1 (2026-12-12, CHUA IN, nay o backup/20261214-dong-bo-1-hub)
+ 2 mau moi. So lay tu brick-system.json + hub-params.json; mach sac + L9110S dung SO DO THAT (Tuan 2026-12-12) thay so giu cho v0.1.
Mau thu (moi cai 1 than rieng, 1 ban, profile 0.28mm Extra Draft):
  fit-rj45     o mach RJ45 34x28 + go ke 3,0 (= ban in thu da khop, Tuan 2026-12-16) + vanh + khe U jack + 4 tru lo O1,5 vit nhon tu tao ren (Tuan 2026-12-16)
  fit-charger  o mach sac CN3302 35,6x17 (so do): go ke 3,0 (Tuan 2026-12-16 +1) + vanh ben + vach sau mieng USB-C + coc chan truoc khe 0,4
  fit-l9110    KHAY PHANG L9110S 29 x 22 (+0,2/ben), 4 go ke goc 2,7 cho chan han + 4 tru O5 lo O1,5 theo lo bo that (2,5 x 6 / 3,5 x 9,5), rong 23, vanh 2 canh dai, 2 dau ho (Tuan 2026-12-16)
  fit-devkit   ESP32-DevKitC V4 (ESP32-D) 29 x 55: dem module 1,0 + vien 1,2 cao 2, bo up chan huong len
               + VONG 3 (Tuan 2026-12-16): mo chan dau anten + 2 lay bam dau USB (hub_parts.devkit_hold)
  fit-cells    2 goi + 2 go chan dau cho 2 cell (O18,4 + 0,4 thiet ke; cell dang co O17,3 -> xop), BMS ranh giua
  fit-tongue-a / fit-tongue-b  go 1,0 x 1,5 + ranh +0,2 (khay <-> tang mach, than <-> nap)
  fit-buck     MOI: LM2596S 20 x 42 tren 2 tru O6 cao 4 (lo O1,5 sau 4,6 o +-8, +-14 - Tuan 2026-12-16: vit tu tao ren; mep tru giu), vanh 2 canh dai, 2 dau ho cho day
  fit-button   MOI: tam day = vach khoi, 2 lo O12,0 (1 khia) / O12,2 (2 khia) cho nut kim loai ren O11,8 + gan mat trong cach tam 8,3
               (chua oc luc giac 14 x 2,3, goc 16,17 -> O16,6): thu ren lot lo nao, oc xoay het vong khong cham gan.
Ra: stl-fit-hub/*.stl. Lenh: python hub/solidcraft/build_fit_test_hub.py  roi slice.py hub/print/print-testing-hub-fit.yaml"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'level-1-preschool', 'solidcraft'))
from brick_lib import load_system, Model, rj45_pocket, Checks
from hub_parts import devkit_hold, charger_posts

def l9110_holes(LT):
    """Lo L9110S trong toa do tam bo: (a doc canh 29, b doc canh w) tu holes_edge [a_tu_canh_ngan, cach_canh_dai, ben]."""
    return [(a - LT['l'] / 2, s * (LT['w'] / 2 - e)) for a, e, s in LT['holes_edge']]


S = load_system()
P = json.load(open(os.path.join(HERE, 'hub-params.json'), encoding='utf-8'))
# so do that (Tuan 2026-12-12, ban bo nao cu) - hub v0.1 con so giu cho; hub v0.2 se dua vao hub-params
P['charger'] = dict(P['charger'], usb_overhang=1.7)          # w/l/t/parts_h lay tu hub-params (Tuan 2026-12-16 vong 2: rong 18)
P['driver'] = dict(P['driver'], l=28.0, h=22.0, comp_t=12.6)
OUT, BUILD = os.path.join(HERE, 'stl-fit-hub'), os.path.join(HERE, 'build')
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
charger_posts(m, B, CH, by0, FL, bz0, k)
k.ge('sac: mieng USB tren san', uz - CH['usb_open_h'] / 2 - FL, 0.5)
bodies.append(B)

# ---------------------------------------------------------------- L9110S KHAY PHANG (Tuan 2026-12-16, thay ranh cam dung)
B = 'fit_l9110'; LT = P['driver']['tray']; c = LT['clear']
hx, hy = LT['l'] / 2 + c, LT['w'] / 2 + c
zb = FL + LT['under']; ztop = zb + LT['t'] + LT['rim_above']
m.box(B, "new", (-hx - LT['rim'], hx + LT['rim']), (-hy - LT['rim'], hy + LT['rim']), (0, FL))
for sx in (-1, 1):                                                                           # 4 go ke goc (chan han o giua bo)
    for sy in (-1, 1):
        xa, xb = sorted((sx * hx, sx * (hx - LT['pad'])))
        ya, yb = sorted((sy * hy, sy * (hy - LT['pad'])))
        m.box(B, "join", (xa, xb), (ya, yb), (FL - 0.05, zb))
for ya, yb in ((-hy - LT['rim'], -hy), (hy, hy + LT['rim'])):                                # vanh 2 canh dai; 2 dau ho (cuc vit xanh + header)
    m.box(B, "join", (-hx - LT['rim'], hx + LT['rim']), (ya, yb), (FL - 0.05, ztop))
for x, y in l9110_holes(LT):                                                                     # 4 tru vit nhon (Tuan 2026-12-16)
    m.A("solid.cylinder", diameter=LT['post_d'], height=LT['under'] + 0.05, base=[x, y, FL - 0.05], axis="Z", operation="join", targets=[B])
    m.A("solid.cylinder", diameter=LT['post_hole_d'], height=LT['under'] + FL - 0.5 + 0.1, base=[x, y, 0.5], axis="Z", operation="cut", targets=[B])
k.ge('l9110: go ke cho chan han', LT['under'], 2.0)
k.ge('l9110: tru vit trong long bo (cach mep)', min(min(LT['l'] / 2 - abs(h[0]), LT['w'] / 2 - abs(h[1])) for h in l9110_holes(LT)) - LT['post_d'] / 2, 0.0)
bodies.append(B)

# ---------------------------------------------------------------- DevKitC-1 (nam ngua)
B = 'fit_devkit'; D = P['devkit']; c, lt = D['clear'], D['lip_t']
dx0, dx1 = 0.0, D['l'] + D['ant']; dy0, dy1 = 0.0, D['w'] + D.get('w_extra', 0.0)   # khay rong them 2 (Tuan 2026-12-16)
pcb_z0 = FL + D['pad'] + D['module_h']; lip_top = pcb_z0 + D['lip']
m.box(B, "new", (dx0 - c - 1.0, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (0, FL))
m.box(B, "join", (dx0 + D['module_x'][0], dx0 + D['module_x'][1]), (dy0 + D['module_y'][0], dy0 + D['module_y'][1]), (FL - 0.05, FL + D['pad']))
m.box(B, "join", (dx0 - c - 1.0, dx1 + c + lt), (dy0 - c - lt, dy0 - c), (FL - 0.05, lip_top))
m.box(B, "join", (dx0 - c - 1.0, dx1 + c + lt), (dy1 + c, dy1 + c + lt), (FL - 0.05, lip_top))
m.box(B, "join", (dx1 + c, dx1 + c + lt), (dy0 - c - lt, dy1 + c + lt), (FL - 0.05, lip_top))
m.box(B, "cut", (dx0 + 6, dx0 + D['module_x'][0] - 4), (dy0 + 4, dy1 - 4), (-0.1, FL + 0.1))     # khoet san duoi header
k.ge('devkit: nut EN/BOOT cach san', D['pad'] + D['module_h'] - D['btn_h'], 0.3)
devkit_hold(m, B, D, dx0, dx0 + D['l'] + D['ant'], dy0, FL, pcb_z0, k, 'devkit')   # Tuan 2026-12-16 vong 2: chua co gi giu bo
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

# ---------------------------------------------------------------- LM2596S (moi)
B = 'fit_buck'; BK = P['buck']; c = 0.2; post_h = 4.0; post_d = 6.0
sc = S['screw']
tap_depth = sc['len'] - BK['t'] + 0.2                                        # vit 6 - bo 1,6 = an 4,4 -> lo 4,6
hx, hy = BK['w'] / 2 + c, BK['l'] / 2 + c
m.box(B, "new", (-hx - 1.2, hx + 1.2), (-hy, hy), (0, FL))
for xa, xb in ((-hx - 1.2, -hx), (hx, hx + 1.2)):                                           # vanh 2 canh dai, 2 dau ho (day ra pad goc)
    m.box(B, "join", (xa, xb), (-hy + 9.0, hy - 9.0), (FL - 0.05, FL + post_h + BK['t'] + 0.6))
for x, y in BK['holes']:
    m.A("solid.cylinder", diameter=post_d, height=post_h + 0.05, base=[x, y, FL - 0.05], axis="Z", operation="join", targets=[B])
    m.A("solid.cylinder", diameter=BK['post_hole_d'], height=tap_depth + 0.1, base=[x, y, FL + post_h - tap_depth], axis="Z", operation="cut", targets=[B])
k.ge('buck: tru cao hon han duoi bo', post_h, 2.5)
k.ge('buck: day con duoi lo vit', FL + post_h - tap_depth, 0.5)
bodies.append(B)

# ---------------------------------------------------------------- nut kim loai O12 + oc 14 (moi)
B = 'fit_button'; NUT = P['button_nut']; T = W; ribr = NUT['ac'] / 2 + 0.2
xs = (-13.0, 13.0)
m.box(B, "new", (-26.0, 26.0), (-12.0, 12.0), (0, T))
for x, d, n in ((xs[0], 12.0, 1), (xs[1], 12.2, 2)):
    m.A("solid.cylinder", diameter=d, height=T + 0.2, base=[x, 0, -0.1], axis="Z", operation="cut", targets=[B])
    for i in range(n):                                                                    # khia danh dau 1 / 2
        m.box(B, "cut", (x - 2.5 + i * 3.0, x - 1.5 + i * 3.0), (10.8, 12.1), (-0.1, T + 0.1))
# gan mat trong (z > T) song song Y, cach tam lo ribr -> oc phai xoay het vong khong cham
for x in xs:
    m.box(B, "join", (x + ribr, x + ribr + 1.2), (-10.0, 10.0), (T - 0.05, T + NUT['t'] + 1.0))
k.ge('nut: gan cach tam > nua goc oc', ribr - NUT['ac'] / 2, 0.2)
bodies.append(B)

DAT = {'fit_cells', 'fit_tongue_a', 'fit_tongue_b', 'fit_button', 'fit_rj45', 'fit_devkit'}   # Tuan 2026-12-16: da in DAT (RJ45 o vong 2, ESP32-D o vong 3) -> khong xuat lai
bodies = [b for b in bodies if b not in DAT]
for b in bodies:
    m.export(b, os.path.join(OUT, b.replace('_', '-') + '.stl'))
res = m.run(os.path.join(BUILD, 'fit-hub.json'), os.path.join(HERE, 'fit-test-hub.sc'), os.path.join(BUILD, 'fit-hub-result.json'))
json.dump({b.replace('_', '-') + '.stl': S['colors'][P['color']] for b in bodies}, open(os.path.join(OUT, 'colors.json'), 'w'), indent=1)
nf = k.report(res)
print('FIT-TEST-HUB %s (%d loi) %d mau thu' % ('PASS' if nf == 0 else 'FAIL', nf, len(bodies)))
sys.exit(1 if nf else 0)
