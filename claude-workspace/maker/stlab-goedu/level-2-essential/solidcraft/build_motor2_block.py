"""Khoi motor cap 2 v0.1 (2026-12-14) - STLab GoEdu cap 2. brick_lib + brick-system.json + motor2-block-params.json
+ so motor TT o level-1-preschool/solidcraft/tt-motor-block-params.json (datasheet, CHUA co hang).
7x14 num x 10 tam: mach RJ45 nua truoc (jack mat -Y nhu moi khoi); motor TT nam doc Y (dau tai sat vach sau +Y, duoi motor
quay ve mach), truc 2 dau ngang X. Moi dau truc ep 1 DAU NOI (double-D -> lo chu thap), co dau noi qua khe vach mo len,
vai dau noi tua mat trong vach -> 2 mat hong deu co lo chu thap lom 0,3. 2 khoi giong het dat canh nhau cung chieu = xe
2 banh thang hang (cung cuc tinh -> cung chieu lan). Banh Technic O50 lo chu thap + truc 3 + bac.
Ra: stl-motor2/ (huong in), asm-motor2/ (vi tri lap, 1 khoi + 2 dau noi + 1 banh/truc/bac mau), motor2-block.sc."""
import json, math, os, sys
import numpy as np, trimesh
HERE = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.abspath(os.path.join(HERE, '..', '..', 'level-1-preschool', 'solidcraft'))
sys.path.insert(0, L1)
from brick_lib import load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks  # noqa: E402

S = load_system()
P = json.load(open(os.path.join(HERE, 'motor2-block-params.json'), encoding='utf-8'))
T = json.load(open(os.path.join(L1, 'tt-motor-block-params.json'), encoding='utf-8'))['tt']
TP = json.load(open(os.path.join(HERE, 'technic-params.json'), encoding='utf-8'))
CH, BU, AXL = TP['cross_hole'], TP['bush'], TP['axle']
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-motor2', 'asm-motor2', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S, under=P['board_under'])

A, R, cl, W = P['adapter'], P['rail'], P['clear'], P['wheel']
FLT, BT, ix, iy = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy']
xc = P['x_center']
y_tab = iy - P['end_gap']                      # dau tai (vach sau +Y)
gy1 = y_tab - T['tab_len']                     # dau hop so
gy0 = gy1 - T['gb_len']                        # mat hop so phia motor
mx0 = y_tab - T['to_can_rear']                 # duoi vo motor
ye0 = y_tab - T['len']                         # het nap duoi + chan han
ya = gy1 - T['shaft_from_gb_end']              # truc ra
za = BT - P['seat_gap_top'] - T['gb_h'] / 2    # tam truc (coi giua chieu cao - TODO)
z_bot, z_top = za - T['gb_h'] / 2, za + T['gb_h'] / 2
fL, fS = xc + T['gb_t'] / 2, xc - T['gb_t'] / 2                 # mat hop so phia dau truc dai (+X) / ngan (-X)
tipL, tipS = fL + T['shaft_out_wheel'], fS - T['shaft_out_back']
rz1 = BT - R['top_gap']

# dau noi: dai chung cho 2 ben (ngan hon ben co khe rong hon)
a_out = g.hx - A['recess']                      # mat ngoai dau noi (cach mat khoi)
a_in = max(fL, -fS) + A['face_gap']             # mat trong (ben hop so xa hon)
a_sh = ix - A['wall_gap']                       # vai O11 -> co O8
LA = a_out - a_in
dd_dep = max(tipL, -tipS) + A['tip_gap'] - a_in  # lo double-D (tinh tu mat trong)
cr_dep = LA - dd_dep - A['web']                 # lo chu thap tu mat ngoai

# de nang hop so + kep motor
m.box(B, "join", (xc - T['gb_t'] / 2 + 1.0, xc + T['gb_t'] / 2 - 1.0), (mx0 + 1.0, gy1 - 0.5), (FLT - 0.05, z_bot))
# ray doc hop so 2 ben (ho quanh dau noi) + ray doc kep motor
ar = A['d'] / 2 + 0.6
for s in (-1, 1):
    xr = xc + s * (T['gb_t'] / 2 + cl)
    xs = sorted((xr, xr + s * R['t']))
    for y0_, y1_ in ((gy0 + 0.3, ya - ar), (ya + ar, gy1)):
        m.box(B, "join", xs, (y0_, y1_), (FLT - 0.05, rz1))
    xm = xc + s * (T['motor_t'] / 2 + cl)
    m.box(B, "join", sorted((xm, xm + s * R['t'])), (mx0 + 1.0, gy0 - 0.3), (FLT - 0.05, rz1))
# khe vach 2 ben cho co dau noi: tron + mo len het go
sd = A['neck_d'] + P['slot_clear']
for s in (-1, 1):
    x0 = s * ix - s * 0.2
    m.A("solid.cylinder", diameter=sd, height=g.hx - ix + 0.4, base=[x0 if s > 0 else -g.hx - 0.2, ya, za], axis="X", operation="cut", targets=[B])
    m.box(B, "cut", sorted((s * (ix - 0.2), s * (g.hx + 0.2))), (ya - sd / 2, ya + sd / 2), (za, BT + S['tongue']['h'] + 0.1))

for name, z0 in (('cap', 0.0), ('cap_asm', BT)):
    block_cap(m, name, g, S, ctx, z0)

# dau noi (in dung: mat trong + lo double-D xuong ban, co + lo chu thap len)
r, f = A['dd_d'] / 2, A['dd_flat'] / 2
m.cyl('adapter', "new", A['d'], 0, a_sh - a_in, 0, 0)
m.cyl('adapter', "join", A['neck_d'], a_sh - a_in - 0.05, LA, 0, 0)
m.cyl('adapter', "cut", A['dd_d'], -0.1, dd_dep, 0, 0)
for s_ in (-1, 1):
    m.box('adapter', "join", (-r - 0.1, r + 0.1), sorted((s_ * f, s_ * (r + 0.1))), (-0.05, dd_dep + 0.05))
for bx_, by_ in ((CH['d'], CH['arm']), (CH['arm'], CH['d'])):
    m.box('adapter', "cut", (-bx_ / 2, bx_ / 2), (-by_ / 2, by_ / 2), (LA - cr_dep, LA + 0.1))

# banh Technic O50 (in phang): 2 ranh chun, lo chu thap xuyen, 6 lo tron
WD, WW = W['d'], W['w']
m.cyl('wheel', "new", WD - 2 * W['groove_d'], 0, WW, 0, 0)
edges = [0.0] + [e for zc_ in W['grooves'] for e in (zc_ - W['groove_w'] / 2, zc_ + W['groove_w'] / 2)] + [WW]
for k in range(0, len(edges), 2):                                  # chi join (cut lat tru bi loi SolidCraft)
    m.cyl('wheel', "join", WD, edges[k], edges[k + 1], 0, 0)
for bx_, by_ in ((CH['d'], CH['arm']), (CH['arm'], CH['d'])):
    m.box('wheel', "cut", (-bx_ / 2, bx_ / 2), (-by_ / 2, by_ / 2), (-0.1, WW + 0.1))
hole = TP['beam']['hole']
for i in range(W['holes_n']):
    a = 2 * math.pi * i / W['holes_n']
    m.cyl('wheel', "cut", hole, -0.1, WW + 0.1, W['holes_r'] * math.cos(a), W['holes_r'] * math.sin(a))

rj45_proxies(m, ctx, S)
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for n in ('body', 'cap', 'adapter', 'wheel'):
    m.export(n, os.path.join(STLD, 'motor2-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n, fn in ASM.items():
    m.export(n, os.path.join(ASMD, fn + '.stl'))

wheel_x0 = g.hx + 0.5
axle_x0 = a_out - cr_dep + 0.1
axle_x1 = axle_x0 + 3 * TP['pitch']
bush_x0 = wheel_x0 + WW
c = Checks()
c.block_common(S, g, ctx)
c.ge('cho han day sau motor -> vanh mach (y)', ye0 - ctx['board_y1'], 8.5)
for i, (x, y) in enumerate(ctx['screws']):
    c.ge('tru vit %d -> kep motor (x)' % i, abs(x - xc) - sc['boss_od'] / 2 - T['motor_t'] / 2 - cl - R['t'], 0.3)
    c.ge('tru vit %d -> dau noi (y)' % i, abs(y - ya) - sc['boss_od'] / 2 - A['d'] / 2, 1.0)
c.ge('tru vit -> vanh mach (y)', ctx['screws'][0][1] - sc['boss_od'] / 2 - ctx['board_y1'], 0.5)
c.ge('dau tai -> vach (y)', iy - y_tab, 0.3)
c.ge('de nang hop so (cao)', z_bot - FLT, 0.0)
c.ge('nap -> dinh hop so', BT - z_top, 0.2)
c.le('nap -> dinh hop so (giu chat)', BT - z_top, 0.5)
c.ge('dau noi duoi san (z)', za - A['d'] / 2 - FLT, 0.5)
c.ge('dau noi duoi nap (z)', BT - (za + A['d'] / 2), 0.5)
c.ge('khe vach tren san (z)', za - sd / 2 - FLT, 1.0)
c.ge('dau noi ben truc dai: cach mat hop so', a_in - fL, 0.3)
c.ge('dau noi ben truc ngan: cach mat hop so', a_in + fS, 0.3)
c.ge('truc dai an vao double-D', tipL - a_in, 7.0)
c.ge('truc ngan an vao double-D', -tipS - a_in, 7.0)
c.ge('lo chu thap sau (truc giu banh)', cr_dep, 8.0)
c.ge('san giua 2 lo', A['web'], 0.4)
c.ge('vach quanh double-D', (A['d'] - A['dd_d']) / 2, 2.0)
c.ge('vach co quanh goc chu thap', A['neck_d'] / 2 - math.hypot(CH['d'] / 2, CH['arm'] / 2), 1.2)
c.ge('vai dau noi rong hon khe vach (moi ben)', (A['d'] - sd) / 2, 1.0)
c.ge('co dau noi dai hon vach', LA - (a_sh - a_in) - (g.hx - ix) + A['recess'], A['wall_gap'] - 0.01)
c.ge('khe co trong vach (moi ben)', (sd - A['neck_d']) / 2, 0.2)
c.ge('dau noi lom trong mat khoi', A['recess'], 0.2)
c.ge('banh lo duoi day khoi >= 2 tam + 0,5 (chan truot)', WD / 2 - za, 2 * S['grid']['plate_h'] + 0.5)
c.ge('banh: day ranh -> lo tron (thit)', WD / 2 - W['groove_d'] - W['holes_r'] - hole / 2, 3.0)
c.ge('banh: lo tron -> lo chu thap (thit)', W['holes_r'] - hole / 2 - CH['d'] / 2 * math.sqrt(2), 3.0)
c.ge('truc 3 an vao bac (x)', axle_x1 - bush_x0, 2.0)
c.le('truc 3 khong lo ra ngoai bac', axle_x1 - (bush_x0 + BU['t']), 0.0)

bodies = m.run(os.path.join(BUILD, 'motor2-block.json'), os.path.join(HERE, 'motor2-block.sc'), os.path.join(BUILD, 'motor2-result.json'))


def box(x0, x1, y0, y1, z0, z1, e=0.05):          # linh kien gia, thu nho e de kiem diem mau
    b = trimesh.creation.box(extents=[x1 - x0 - 2 * e, y1 - y0 - 2 * e, z1 - z0 - 2 * e])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return b


def along_x(mesh, x0, sign):                       # z cuc bo -> +-X the gioi, dat goc tai (x0, ya, za)
    mm = mesh.copy()
    mm.apply_transform(trimesh.transformations.rotation_matrix(sign * np.pi / 2, [0, 1, 0]))
    mm.apply_translation([x0, ya, za])
    return mm


sh = trimesh.creation.cylinder(radius=T['shaft_d'] / 2 - 0.05, height=tipL - tipS, sections=48)
sh.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
sh.apply_translation([(tipL + tipS) / 2, ya, za])
tt = trimesh.util.concatenate([
    box(fS, fL, gy0, gy1, z_bot, z_top),                                                          # hop so
    box(xc - T['tab_t'] / 2, xc + T['tab_t'] / 2, gy1 - 0.1, y_tab, za - T['tab_h'] / 2, za + T['tab_h'] / 2),   # tai
    box(xc - T['motor_t'] / 2, xc + T['motor_t'] / 2, mx0, gy0 + 0.1, z_bot, z_top),              # kep + vo motor
    box(xc - T['can_t'] / 2, xc + T['can_t'] / 2, ye0, mx0 + 0.1, za - T['endcap_h'] / 2, za + T['endcap_h'] / 2)])  # nap duoi
tt.export(os.path.join(ASMD, 'x-gearbox-tt.stl'))
sh.export(os.path.join(ASMD, 'x-shaft-tt.stl'))
ad = trimesh.load(os.path.join(STLD, 'motor2-adapter.stl'))
adL, adS = along_x(ad, a_in, 1), along_x(ad, -a_in, -1)
adL.export(os.path.join(ASMD, 'adapter-a.stl'))
adS.export(os.path.join(ASMD, 'adapter-b.stl'))
wh = along_x(trimesh.load(os.path.join(STLD, 'motor2-wheel.stl')), wheel_x0, 1)
wh.export(os.path.join(ASMD, 'x-wheel.stl'))
ax_m = box(axle_x0, axle_x1, ya - AXL['d'] / 2, ya + AXL['d'] / 2, za - AXL['arm'] / 2, za + AXL['arm'] / 2)
ax_m.export(os.path.join(ASMD, 'x-axle-3.stl'))
bu = trimesh.creation.cylinder(radius=BU['d'] / 2, height=BU['t'], sections=48)
bu = along_x(bu, bush_x0 + BU['t'] / 2, 1)
bu.apply_translation([0, 0, 0])
bu.export(os.path.join(ASMD, 'x-bush.stl'))
import shutil
for n in ('adapter', 'wheel'):                                      # ban in 2 cai (slice.py: moi file 1 vat)
    shutil.copyfile(os.path.join(STLD, 'motor2-%s.stl' % n), os.path.join(STLD, 'motor2-%s-02.stl' % n))
json.dump({'motor2-body.stl': S['colors'][P['color']], 'motor2-cap.stl': S['colors']['cap'],
           'motor2-adapter.stl': S['colors']['brain'], 'motor2-adapter-02.stl': S['colors']['brain'],
           'motor2-wheel.stl': '#3A3A3A', 'motor2-wheel-02.stl': '#3A3A3A'},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)


def n_in(mesh, pts, step=500):
    return int(sum(mesh.contains(pts[i:i + step]).sum() for i in range(0, len(pts), step)))


body_m, cap_m = trimesh.load(os.path.join(ASMD, 'body.stl')), trimesh.load(os.path.join(ASMD, 'cap.stl'))
brd = trimesh.load(os.path.join(ASMD, 'x-board-rj45.stl'))
pts = tt.sample(12000)
c.le('motor TT gia xuyen than (diem)', n_in(body_m, pts), 0)
c.le('motor TT gia xuyen nap (diem)', n_in(cap_m, pts), 0)
c.le('motor TT gia xuyen mach RJ45 (diem)', n_in(brd, pts), 0)
for nm, am in (('dau noi +X', adL), ('dau noi -X', adS)):
    ap = am.sample(5000)
    c.le(nm + ' xuyen than (diem)', n_in(body_m, ap), 0)
    c.le(nm + ' xuyen nap (diem)', n_in(cap_m, ap), 0)
    c.le(nm + ' xuyen hop so (diem)', n_in(box(fS, fL, gy0, gy1, z_bot, z_top, e=0), ap), 0)
c.le('banh xuyen than (diem)', n_in(body_m, wh.sample(4000)), 0)
c.le('dau noi: so khoi roi', len(ad.split()), 1)
nf = c.report(bodies)
print('MOTOR2-BLOCK %s (%d loi) %dx%d num, cao %.1f, truc y %.1f z %.1f, dau noi dai %.1f (double-D %.1f, chu thap %.1f), banh O%.0f lo duoi day %.1f' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H'], ya, za, LA, dd_dep, cr_dep, WD, WD / 2 - za))
sys.exit(1 if nf else 0)
