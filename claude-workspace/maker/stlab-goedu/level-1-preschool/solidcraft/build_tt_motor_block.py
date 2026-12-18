"""Khoi motor vang TT v0.1 (2026-12-06, tu datasheet LC Dynamics MJ-22ZC - CHUA co hang) - STLab GoEdu cap 0.
brick_lib + brick-system.json + tt-motor-block-params.json. 11x8 num x 10 tam: mach RJ45 nua truoc; motor TT nam ngang nua sau
(than doc X, dau tai sat vach +X, duoi motor + day ve -X), truc D 2 dau ngang Y: dau dai 9,3 qua khe vach +Y (mo len, banh che),
dau ngan 8,7 xuyen ray phia mach (khoet). Hop so ngoi tren de nang, dem vach +Y giu hop so (kep motor rong hon 1,9/ben), nap de
tren hop so (khe 0,2). Banh O44 + 2 ranh chun nhu khoi 030, lo double-D TT + vit M2 vao lo tam truc.
Linh kien gia (hop chu nhat theo ban ve) chi de xem lap + kiem va cham. Ra: stl-tt-motor/, asm-tt-motor/, tt-motor-block.sc."""
import json, os, sys
import numpy as np, trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks, collide_pairs

S = load_system()
P = json.load(open(os.path.join(HERE, 'tt-motor-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-tt-motor', 'asm-tt-motor', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S, under=P['board_under'])

T, cl, R, H = P['tt'], P['clear'], P['rail'], P['hub']
FLT, BT, ix, iy = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy']
x_tab = ix - P['end_gap']                      # dau tai
gx1 = x_tab - T['tab_len']                     # dau hop so
gx0 = gx1 - T['gb_len']                        # mat hop so phia motor
mx0 = x_tab - T['to_can_rear']                 # duoi vo motor
xe0 = x_tab - T['len']                         # het nap duoi + chan han
xa = gx1 - T['shaft_from_gb_end']              # truc ra
yc = iy - P['face_gap'] - T['motor_t'] / 2     # tam be day (kep motor sat vach +Y)
gy0, gy1 = yc - T['gb_t'] / 2, yc + T['gb_t'] / 2
cy0 = yc - T['motor_t'] / 2                    # mat kep motor phia mach
za = BT - P['seat_gap_top'] - T['gb_h'] / 2    # truc ra (coi giua chieu cao - TODO)
z_bot, z_top = za - T['gb_h'] / 2, za + T['gb_h'] / 2
sd = P['wall_slot_d']
nr = T['shaft_d'] / 2 + R['shaft_notch']
rz1 = BT - R['top_gap']

# de nang hop so + kep motor (cung mat day)
m.box(B, "join", (mx0 + 1.0, gx1 - 0.5), (gy0 + 1.0, gy1 - 1.0), (FLT - 0.05, z_bot))
# dem vach +Y giu mat hop so (2 ben khe truc)
for a0, a1 in ((gx0 + 1.0, xa - sd / 2 - 1.0), (xa + sd / 2 + 1.0, gx1 - 0.5)):
    m.box(B, "join", (a0, a1), (gy1 + P['face_gap'], iy + 0.05), (FLT - 0.05, rz1))
# ray A doc hop so (khoet quanh truc sau), ray B doc kep motor
ry1 = gy0 - cl
m.box(B, "join", (gx0 + 0.3, xa - nr), (ry1 - R["t"], ry1), (FLT - 0.05, rz1))   # cach mat kep motor 0,3
m.box(B, "join", (xa + nr, gx1), (ry1 - R['t'], ry1), (FLT - 0.05, rz1))
m.box(B, "join", (xa - nr - 0.05, xa + nr + 0.05), (ry1 - R['t'], ry1), (FLT - 0.05, za - nr))
rb1 = cy0 - cl
m.box(B, "join", (mx0 + 1.0, gx0 + 0.05), (rb1 - R['t'], rb1), (FLT - 0.05, rz1))
# khe vach +Y cho truc ra: tron + mo len het go
m.A("solid.cylinder", diameter=sd, height=g.hy - gy1 + 0.4, base=[xa, gy1 - 0.2, za], axis="Y", operation="cut", targets=[B])
m.box(B, "cut", (xa - sd / 2, xa + sd / 2), (gy1 - 0.2, g.hy + 0.2), (za, BT + S['tongue']['h'] + 0.1))

block_cap(m, 'cap', g, S, ctx, 0.0)
m.copy('cap', 'cap_asm', dz=BT)            # nap o vi tri lap = ban sao dich len (1 lenh, khong dung lai - 2026-12-18)

# banh O44 + chun: in phang mat trong xuong ban, num len; lo double-D tu day; vit M2 qua tam
st = S['stud']
WD, WW = H['wheel_d'], H['wheel_w']
m.cyl('hub', "new", WD - 2 * H['groove_d'], 0, WW, 0, 0)
edges = [0.0] + [e for zc in H['grooves'] for e in (zc - H['groove_w'] / 2, zc + H['groove_w'] / 2)] + [WW]
for k in range(0, len(edges), 2):                                  # chi join (cut lat tru bi loi SolidCraft)
    m.cyl('hub', "join", WD, edges[k], edges[k + 1], 0, 0)
for x, y in H['studs']:
    m.cyl('hub', "join", st['d'], WW - 0.1, WW + st['h'], x, y)
r, f = H['bore_d'] / 2, H['bore_flat'] / 2
m.cyl('hub', "cut", H['bore_d'], -0.1, H['bore_depth'], 0, 0)
for s_ in (-1, 1):
    m.box('hub', "join", (-r - 0.1, r + 0.1), sorted((s_ * f, s_ * (r + 0.1))), (-0.05, H['bore_depth'] + 0.05))
m.cyl('hub', "cut", H['screw_clear'], H['bore_depth'] - 0.1, WW + 0.1, 0, 0)
m.cyl('hub', "cut", H['screw_head_d'], WW - H['screw_head_depth'], WW + 0.1, 0, 0)

rj45_proxies(m, ctx, S)
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for n in ('body', 'cap', 'hub'):
    m.export(n, os.path.join(STLD, 'tt-motor-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n, fn in ASM.items():
    m.export(n, os.path.join(ASMD, fn + '.stl'))

hub_y0 = g.hy + H['wall_gap']
shaft_tip = gy1 + T['shaft_out_wheel']
shaft_back = gy0 - T['shaft_out_back']
c = Checks()
c.block_common(S, g, ctx)
c.ge('ray B -> vanh bo RJ45 (y)', (rb1 - R['t']) - ctx['board_y1'], 0.5)
c.ge('ray -> tru vit nap (y)', (ry1 - R['t']) - (ctx['screws'][1][1] + sc['boss_od'] / 2), 0.5)
c.ge('tru vit -> vanh bo (x)', (ctx['screws'][1][0] - sc['boss_od'] / 2) - ctx['board_x'], 0.5)
c.ge('truc sau -> vanh bo RJ45 (y)', shaft_back - ctx['board_y1'], 1.0)
c.ge('truc sau -> tru vit (x)', (ctx['screws'][1][0] - sc['boss_od'] / 2) - (xa + T['shaft_d'] / 2), 0.5)
c.ge('duoi motor -> tru vit (x)', xe0 - (ctx['screws'][0][0] + sc['boss_od'] / 2), 0.5)
c.ge('cho han day sau motor (x)', xe0 + ix, 10.0)
c.ge('dau tai -> vach (x)', ix - x_tab, 0.3)
c.ge('de nang hop so (cao)', z_bot - FLT, 0.0)
c.ge('nap -> dinh hop so', BT - z_top, 0.2)
c.le('nap -> dinh hop so (giu chat)', BT - z_top, 0.5)
c.ge('khe vach tren san (z)', za - sd / 2 - FLT, 1.0)
c.ge('khe vach rong hon truc', sd - T['shaft_d'], 0.3)
c.ge('ray A: khoet truc sau (r)', nr - T['shaft_d'] / 2, 0.5)
c.ge('truc an vao lo double-D (+ vit M2)', shaft_tip - hub_y0, 4.5)
c.le('truc ngan hon lo double-D', shaft_tip - hub_y0, H['bore_depth'] - 0.5)
c.ge('lo double-D rong hon truc (d)', H['bore_d'] - T['shaft_d'], 0.2)
c.ge('lo double-D rong hon truc (vat)', H['bore_flat'] - T['shaft_flat'], 0.2)
c.ge('may o -> vach (y)', H['wall_gap'], 0.4)
c.ge('banh che khe vach (z)', za + WD / 2 - (BT + S['tongue']['h']), 0.5)
c.ge('banh thap hon day khoi >= 1 tam + 1', WD / 2 - za, S['grid']['plate_h'] + 1.0)
c.ge('vanh ngoai ranh chun (z)', H['grooves'][0] - H['groove_w'] / 2, 1.5)
c.ge('go giua 2 ranh chun (z)', H['grooves'][1] - H['grooves'][0] - H['groove_w'], 1.5)
c.ge('vanh trong ranh chun (z)', WW - H['grooves'][1] - H['groove_w'] / 2, 1.5)
c.ge('day ranh -> lo double-D (thit)', WD / 2 - H['groove_d'] - r, 8.0)
c.ge('num trong mat banh', WD / 2 - H['groove_d'] - (4 * 2 ** 0.5 + st['d'] / 2), 0.8)
c.ge('bac dau vit -> num (thit)', 4 * 2 ** 0.5 - st['d'] / 2 - H['screw_head_d'] / 2, 0.5)
c.ge('thit giua lo vit va day double-D', WW - H['screw_head_depth'] - H['bore_depth'], 2.0)

bodies = m.run(os.path.join(BUILD, 'tt-motor-block.json'), os.path.join(HERE, 'tt-motor-block.sc'), os.path.join(BUILD, 'tt-motor-result.json'))


def box(x0, x1, y0, y1, z0, z1, e=0.05):          # linh kien gia, thu nho e de kiem diem mau
    b = trimesh.creation.box(extents=[x1 - x0 - 2 * e, y1 - y0 - 2 * e, z1 - z0 - 2 * e])
    b.apply_translation([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2])
    return b


sh = trimesh.creation.cylinder(radius=T['shaft_d'] / 2 - 0.05, height=shaft_tip - shaft_back, sections=48)
sh.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
sh.apply_translation([xa, (shaft_tip + shaft_back) / 2, za])
tt = trimesh.util.concatenate([
    box(gx0, gx1, gy0, gy1, z_bot, z_top),                                                       # hop so
    box(gx1 - 0.1, x_tab, yc - T['tab_t'] / 2, yc + T['tab_t'] / 2, za - T['tab_h'] / 2, za + T['tab_h'] / 2),  # tai
    box(mx0, gx0 + 0.1, cy0, cy0 + T['motor_t'], z_bot, z_top),                                  # kep + vo motor
    box(xe0, mx0 + 0.1, yc - T['can_t'] / 2, yc + T['can_t'] / 2, za - T['endcap_h'] / 2, za + T['endcap_h'] / 2),  # nap duoi
    sh])
tt.export(os.path.join(ASMD, 'x-gearbox-tt.stl'))
CYC = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)     # may o: z -> +Y
hm = trimesh.load(os.path.join(STLD, 'tt-motor-hub.stl'))
hm.apply_transform(CYC)
hm.apply_translation([xa, hub_y0, za])
hm.export(os.path.join(ASMD, 'hub.stl'))
json.dump({'tt-motor-body.stl': S['colors'][P['color']], 'tt-motor-cap.stl': S['colors']['cap'], 'tt-motor-hub.stl': S['colors']['brain']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
body_m, cap_m = trimesh.load(os.path.join(ASMD, 'body.stl')), trimesh.load(os.path.join(ASMD, 'cap.stl'))
brd = trimesh.load(os.path.join(ASMD, 'x-board-rj45.stl'))
parts = {'tt%d' % i: p for i, p in enumerate(tt.split(only_watertight=False))}   # tt = cac hop chong nhau: tung manh kin rieng -> giao khoi dung
hit = collide_pairs({'body': body_m, 'cap': cap_m, 'board': brd, 'hub': hm, **parts},              # giao khoi, 2026-12-18
                    [(p, s) for p in parts for s in ('body', 'cap', 'board')] + [('hub', 'body')], os.path.join(BUILD, 'collide-tt'))
for s, vn in (('body', 'than'), ('cap', 'nap'), ('board', 'mach RJ45')):
    rs = [hit[p, s] for p in parts]
    c.no_hit('motor TT gia xuyen %s' % vn, {'points': sum(r['points'] for r in rs)} if any('points' in r for r in rs)
             else {'vol': sum(r['vol'] for r in rs)})
hub_s = trimesh.load(os.path.join(STLD, 'tt-motor-hub.stl'))
c.le('banh: so khoi roi', len(hub_s.split()), 1)
for zc in [H['grooves'][0] - H['groove_w'] / 2 - 1.0, (H['grooves'][0] + H['grooves'][1]) / 2, WW - 1.0]:
    sec = hub_s.section([0, 0, 1], [0, 0, zc])
    c.ge('banh: vanh O44 tai z %.1f (mm2)' % zc, 0 if sec is None else sec.to_2D()[0].area, 1400.0)
c.no_hit('may o xuyen than', hit['hub', 'body'])
nf = c.report(bodies)
print('TT-MOTOR-BLOCK %s (%d loi) %dx%d num, cao %.1f, truc ra x %.1f z %.1f, de nang %.2f, banh O%.0f thap hon day khoi %.1f' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H'], xa, za, z_bot - FLT, WD, WD / 2 - za))
sys.exit(1 if nf else 0)
