"""Khoi motor v0.1 (NHAP 2026-12-04, phien tu chay) - block-coding-car ban mau giao. brick_lib + brick-system.json + motor-block-params.json.
12x7 num, cao 9 tam: mach RJ45 nua truoc (go ke nang de khe tren jack giu 1,2); motor 030 + hop so 1 truc CyberBrick nam ngang
nua sau (truc motor doc X, mat truc ra tua vach sau +Y), tha tu tren xuong: truc double-D qua khe vach mo len (banh che khe),
ray truoc + goi do duoi hop so/duoi motor, nap de len vo hop so (khe 0,2). May o in (lop cao su LA027) lo double-D ep MEC-1,
mat ngoai 4 num 2x2. Ra: stl-motor/, asm-motor/ (+ hop so, lop chinh hang), motor-block.sc."""
import json, os, sys
import numpy as np, trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'motor-block-params.json'), encoding='utf-8'))
WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-motor', 'asm-motor', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S, under=P['board_under'])

G, cl, R, H = P['gearbox'], P['clear'], P['rail'], P['hub']
FLT, BT, ix, iy = ctx['FLT'], ctx['BT'], ctx['ix'], ctx['iy']
# STL hop so -> khoi: X = z_stl + ox, Y = y_stl + oy, Z = -x_stl + oz (doi xung theo x_stl)
ox = -ix + P['conn_space'] - G['motor_z0']
oy = iy - G['y_face'] - P['face_gap']
oz = FLT + P['seat_pad'] + G['w'] / 2
X = lambda z: z + ox
Y = lambda y: y + oy
gx0, gx1, gxs = X(G['z0']), X(G['z1']), X(G['z_step'])         # vo hop so: sau, truoc, bac hep/rong
gy0, gy1 = Y(G['y0']), Y(G['y_face'])
xa = X(G['out_z'])                                              # truc ra
za = oz
mx0 = X(G['motor_z0'])
my0, my1 = Y(G['motor_y0']), Y(G['motor_y1'])
z_top = oz + G['w'] / 2

# de ngoi nua truoc vo (rong 22) + goi do nua sau (hep 18) + goi do duoi motor
m.box(B, "join", (gxs, gx1), (gy0 + 1.0, gy1 - 1.0), (FLT - 0.05, FLT + P['seat_pad']))
m.box(B, "join", (gx0 + 1.0, gxs - 0.5), (gy0 + 1.0, gy1 - 1.0), (FLT - 0.05, oz - G['w_rear'] / 2 - P['saddle_gap']))
m.box(B, "join", (mx0 + 3.0, gx0 - 0.5), (my0 + 1.0, my1 - 1.0), (FLT - 0.05, oz - G['motor_x'] - P['saddle_gap']))
# ray truoc vo hop so (ben phia mach), suot chieu dai vo
ry1 = gy0 - cl
m.box(B, "join", (gx0, gx1), (ry1 - R['t'], ry1), (FLT - 0.05, BT - R['top_gap']))
# khe vach sau +Y cho truc ra: tron + mo len het go
sd = P['wall_slot_d']
m.A("solid.cylinder", diameter=sd, height=g.hy - iy + 0.4, base=[xa, iy - 0.2, za], axis="Y", operation="cut", targets=[B])
m.box(B, "cut", (xa - sd / 2, xa + sd / 2), (iy - 0.2, g.hy + 0.2), (za, BT + S['tongue']['h'] + 0.1))

for name, z0 in (('cap', 0.0), ('cap_asm', BT)):
    block_cap(m, name, g, S, ctx, z0)

# may o: in phang mat trong xuong ban, num len; lo double-D tu day
st = S['stud']
hz1 = H['flange_t'] + H['tire_w'] + 0.2
hz2 = hz1 + H['face_t']
cone_h = (H['flange_d'] - H['body_d']) / 2
m.cyl('hub', "new", H['flange_d'], 0, H['flange_t'], 0, 0)
m.cyl('hub', "join", H['body_d'], H['flange_t'] - 0.05, hz1 + 0.05, 0, 0)
m.A("solid.cone", base=[0, 0, hz1 - cone_h], axis="Z", height=cone_h, radius=H['body_d'] / 2, top_radius=H['flange_d'] / 2,
    operation="join", targets=['hub'])
m.cyl('hub', "join", H['flange_d'], hz1 - 0.05, hz2, 0, 0)
for x, y in H['studs']:
    m.cyl('hub', "join", st['d'], hz2 - 0.1, hz2 + st['h'], x, y)
r, f = H['bore_d'] / 2, H['bore_flat'] / 2
m.cyl('hub', "cut", H['bore_d'], -0.1, H['bore_depth'], 0, 0)
for s in (-1, 1):                                               # 2 mat vat
    m.box('hub', "join", (-r - 0.1, r + 0.1), sorted((s * f, s * (r + 0.1))), (-0.05, H['bore_depth'] + 0.05))

rj45_proxies(m, ctx, S)
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for n in ('body', 'cap', 'hub'):
    m.export(n, os.path.join(STLD, 'motor-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n, fn in ASM.items():
    m.export(n, os.path.join(ASMD, fn + '.stl'))

hub_y0 = g.hy + H['wall_gap']
shaft_tip = Y(G['shaft_y1'])
c = Checks()
c.block_common(S, g, ctx)
c.ge('ray truoc -> vanh bo RJ45 (y)', (ry1 - R['t']) - ctx['board_y1'], 0.5)
c.ge('ray truoc -> tru vit nap (y)', (ry1 - R['t']) - (ctx['screws'][0][1] + sc['boss_od'] / 2), 0.5)
c.ge('tru vit -> vanh bo (x)', (ctx['screws'][1][0] - sc['boss_od'] / 2) - ctx['board_x'], 0.5)
c.ge('dau truoc vo hop so -> vach (x)', ix - gx1, 0.2)
c.ge('cho cam day SH sau motor (x)', mx0 + ix, 10.0)
c.ge('vo hop so ngoi tren san', P['seat_pad'], 0.0)
c.ge('nap -> dinh vo hop so', BT - z_top, 0.2)
c.le('nap -> dinh vo hop so (giu chat)', BT - z_top, 0.5)
c.ge('khe vach tren san (z)', za - sd / 2 - FLT, 1.0)
c.ge('khe vach rong hon truc', sd - G['shaft_d'], 0.2)
c.ge('truc an vao lo double-D', shaft_tip - hub_y0, 5.0)
c.le('truc ngan hon lo double-D', shaft_tip - hub_y0, H['bore_depth'] - 0.5)
c.ge('may o -> vach (y)', H['wall_gap'], 0.4)
c.ge('may o che khe vach (z)', za + H['flange_d'] / 2 - (BT + S['tongue']['h']), 0.5)
c.ge('cao gam: lop thap hon day khoi', H['tire_od'] / 2 - za, 2.0)
c.ge('lop rong <= than may o', hz1 - H['flange_t'] - H['tire_w'], 0.1)
c.ge('num may o trong mat', H['flange_d'] / 2 - (4 * 2 ** 0.5 + st['d'] / 2), 0.8)
c.ge('vanh lo double-D', H['body_d'] / 2 - r, 8.0)

bodies = m.run(os.path.join(BUILD, 'motor-block.json'), os.path.join(HERE, 'motor-block.sc'), os.path.join(BUILD, 'motor-result.json'))
ROT = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]], float)     # x_stl -> -Z, z_stl -> X
gm = trimesh.load(os.path.join(WS, G['stl']))
gm.apply_transform(ROT)
gm.apply_translation([ox, oy, oz])
gm.export(os.path.join(ASMD, 'x-gearbox-030.stl'))
CYC = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1]], float)     # may o: z -> +Y
hm = trimesh.load(os.path.join(STLD, 'motor-hub.stl'))
hm.apply_transform(CYC)
hm.apply_translation([xa, hub_y0, za])
hm.export(os.path.join(ASMD, 'hub.stl'))
tm = trimesh.load(os.path.join(WS, 'community/cyberbrick-official/models/la027-phi33-7x13-85mm-rubber-tire/phi33-7x13-85mm-rubber-tire.stl'))
tm.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1]))   # truc lop x -> y
tb = tm.bounds
tm.apply_translation([xa - tb[:, 0].mean(), hub_y0 + H['flange_t'] + 0.1 - tb[0, 1], za - tb[:, 2].mean()])
tm.export(os.path.join(ASMD, 'x-tire-la027.stl'))
json.dump({'motor-body.stl': S['colors'][P['color']], 'motor-cap.stl': S['colors']['cap'], 'motor-hub.stl': S['colors']['brain']},
          open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
# va cham linh kien gia voi than / nap (diem mau nam trong)
body_m, cap_m = trimesh.load(os.path.join(ASMD, 'body.stl')), trimesh.load(os.path.join(ASMD, 'cap.stl'))
pts = gm.sample(8000)
c.le('hop so gia xuyen than (diem)', int(body_m.contains(pts).sum()), 0)
c.le('hop so gia xuyen nap (diem)', int(cap_m.contains(pts).sum()), 0)
c.le('may o xuyen than (diem)', int(body_m.contains(hm.sample(4000)).sum()), 0)
nf = c.report(bodies)
print('MOTOR-BLOCK %s (%d loi) %dx%d num, cao %.1f, truc ra x %.1f z %.1f, lop thap hon day khoi %.1f' % (
    'PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H'], xa, za, H['tire_od'] / 2 - za))
sys.exit(1 if nf else 0)
