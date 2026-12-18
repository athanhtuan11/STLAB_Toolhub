"""Khoi cam bien cham v0.1 (NHAP 2026-12-04) - STLab GoEdu cap 0 (mau giao). brick_lib + brick-system.json (so chung)
+ touch-block-params.json (so rieng). 6x8 num, cao 8 tam: than cam (vay, san, vach, go, 2 vit day) + nap trang co lo O20,4;
mach RJ45 ban ngang nua truoc; nut CyberBrick XA008 nam phang nua sau, bat 2 vit M2.5x6 tu tren vao 2 tru (lo O2,7 cua bo);
mu nut O20 (cam) co go chan O23 duoi nap -> khong roi ra, ti len dinh nut. Giao thuc v3 (PROTOCOL muc 10-11).
Ra: stl-touch/ (huong in), asm-touch/ (vi tri lap + linh kien gia), touch-block.sc. Skill: stlab-brick-block."""
import json, os, sys, math
import numpy as np, trimesh
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks, collide_pairs

WS = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
S = load_system()
P = json.load(open(os.path.join(HERE, 'touch-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-touch', 'asm-touch', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S)
FLT, BT, H, sc = ctx['FLT'], ctx['BT'], ctx['H'], S['screw']

N, C = P['button'], P['cap']
yc = N['yc']
pcb_z0 = FLT + N['post_h']                         # mat duoi PCB nut
pcb_z1 = pcb_z0 + N['pcb_t']
plunger_top = pcb_z1 + N['plunger_above_pcb']
posts = [(0.0, yc - N['hole_off']), (0.0, yc + N['hole_off'])]
tap_bot = pcb_z0 - (N['pcb_screw_len'] - N['pcb_t']) - 0.3
for x, y in posts:                                 # 2 tru do PCB, lo tu ren cho vit M2.5 tu tren
    m.cyl(B, "join", N['post_d'], FLT - 0.05, pcb_z0, x, y)
    m.cyl(B, "cut", sc['tap_d'], tap_bot, pcb_z0 + 0.1, x, y)

# ---- mu nut: in go chan up xuong ban (khong phan nho ra), ti len dinh nut
cap_z_bot = plunger_top                            # nghi tren dinh nut
fl_top = BT - C['top_gap']
cap_top = H + C['proud']


def cap_part(name, dz):
    m.cyl(name, "new", C['flange_d'], cap_z_bot - dz, fl_top - dz, 0, yc)
    m.cyl(name, "join", C['d'], fl_top - dz - 0.05, cap_top - C['chamfer'] - dz, 0, yc)
    m.cyl(name, "join", C['d'] - 2 * C['chamfer'], cap_top - C['chamfer'] - dz - 0.05, cap_top - dz, 0, yc)


cap_part('button_cap', cap_z_bot)                  # in: mat duoi go chan tai z = 0
m.copy('button_cap', 'button_cap_asm', dz=cap_z_bot)   # = cap_part(.., 0.0): ban sao dich len (2026-12-18)

hole_d = C['d'] + 2 * C['hole_clear']
st_r = S['stud']['d'] / 2


def skip(x, y):
    return math.hypot(x, y - yc) - st_r < hole_d / 2 + 0.6


cap_holes_circ = (0, yc, hole_d)
block_cap(m, 'cap', g, S, ctx, 0.0, stud_skip=skip)
m.cyl('cap', "cut", hole_d, -0.1, S['block']['cap_t'] + 0.1, 0, yc)
m.copy('cap', 'cap_asm', dz=BT)            # nap o vi tri lap = ban sao dich len (1 lenh, khong dung lai - 2026-12-18)

# ---- linh kien gia
rj45_proxies(m, ctx, S)
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)
for i, (x, y) in enumerate(posts):
    m.cyl('x_pcbscrew%d' % i, "new", 2.5, pcb_z1 + 1.5 - N['pcb_screw_len'], pcb_z1, x, y)
    m.cyl('x_pcbscrew%d' % i, "join", 4.4, pcb_z1, pcb_z1 + 1.4, x, y)

for n, f in (('body', 'touch-body'), ('cap', 'touch-cap'), ('button_cap', 'touch-button-cap')):
    m.export(n, os.path.join(STLD, f + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'button_cap_asm': 'button-cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b', 'x_pcbscrew0': 'x-screw-pcb-a', 'x_pcbscrew1': 'x-screw-pcb-b'}
for n, f in ASM.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))

c = Checks()
c.block_common(S, g, ctx)
pcb_y0, pcb_y1 = yc - N['pcb_l'] / 2 - N['pcb_clear'], yc + N['pcb_l'] / 2 + N['pcb_clear']
c.ge('vanh bo RJ45 -> PCB nut (y)', pcb_y0 - ctx['board_y1'], 0.3)
c.ge('PCB nut -> vach sau (y)', ctx['iy'] - pcb_y1, 0.0)
c.ge('PCB nut -> tru vit nap (x)', (abs(P['screws'][0][0]) - sc['boss_od'] / 2) - (N['pcb_w'] / 2 + N['pcb_clear']), 0.5)
dsc = math.hypot(P['screws'][1][0], P['screws'][1][1] - yc)
c.ge('go chan mu -> tru vit nap', dsc - sc['boss_od'] / 2 - C['flange_d'] / 2, 0.5)
c.ge('lo nap -> lo vit nap (thanh nhua)', dsc - sc['tap_d'] / 2 - hole_d / 2, 1.0)
c.ge('dau SH duoi PCB -> san', pcb_z0 - N['under_pcb'] - FLT, 1.0)
c.ge('vit PCB an vao tru', N['pcb_screw_len'] - N['pcb_t'], 3.5)
c.ge('lo tu ren tru khong thung san', tap_bot - ctx['SKH'], 0.3)
c.ge('go chan mu day', fl_top - cap_z_bot, 1.5)
c.ge('khe go chan -> nap (mu nho len khi nha)', C['top_gap'], 0.2)
c.ge('mu O (tay be)', C['d'], 20.0)
c.ge('mu nho tren mat nap >= num', C['proud'], S['stud']['h'])
c.ge('go chan rong hon lo nap (giu mu)', (C['flange_d'] - hole_d) / 2, 1.0)
c.ge('go chan -> vach sau', ctx['iy'] - (yc + C['flange_d'] / 2), 1.0)
c.ge('go chan -> jack RJ45 (y)', (yc - C['flange_d'] / 2) - (ctx['jack_y0'] + S['jack']['d']), 1.0)
c.ge('go chan cao hon than nut 12x12', cap_z_bot - (pcb_z1 + 3.4), 3.0)
c.ge('tru PCB -> vanh bo RJ45 (y)', (posts[0][1] - N['post_d'] / 2) - ctx['board_y1'], 0.5)
studs_left = [(x, y) for x in g.sx for y in g.sy if not skip(x, y)]
c.ge('num con lai -> lo mu (min)', min(math.hypot(x, y - yc) - st_r for x, y in studs_left) - hole_d / 2, 0.6)
c.ge('so num con tren nap', len(studs_left), 20)

bodies = m.run(os.path.join(BUILD, 'touch-block.json'), os.path.join(HERE, 'touch-block.sc'), os.path.join(BUILD, 'touch-result.json'))

# nut XA008 that (STL hang): comp x (29) -> y, comp z (13, tam 6,5) -> x, comp y (phap tuyen, +y = phia nut) -> z
bm = trimesh.load(os.path.join(WS, N['stl']))
bm.apply_translation(-bm.bounds.mean(0) * [1, 1, 0] - [0, 0, 6.5])
R = np.eye(4)
R[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]
bm.apply_transform(R)
bm.apply_translation([0, yc, pcb_z0 - N['pcb_y0_src']])
bm.export(os.path.join(ASMD, 'x-button-xa008.stl'))
bb = bm.bounds
c.ge('nut that: dinh nut = day mu (do)', -abs(bb[1, 2] - cap_z_bot), -0.05)
body_m = trimesh.load(os.path.join(ASMD, 'body.stl'))
cap_m = trimesh.load(os.path.join(ASMD, 'cap.stl'))
bc_m = trimesh.load(os.path.join(ASMD, 'button-cap.stl'))
bm_up = bm.copy()
bm_up.apply_translation([0, 0, 0.1])                              # nang 0,1: bo mat ti PCB len tru (nhu gate cu)
hit = collide_pairs({'body': body_m, 'cap': cap_m, 'btn': bm, 'btn_up': bm_up, 'bcap': bc_m},   # giao khoi, 2026-12-18
                    [('btn_up', 'body'), ('btn', 'cap'), ('bcap', 'body'), ('bcap', 'cap')], os.path.join(BUILD, 'collide-touch'))
c.no_hit('nut that xuyen than (nang 0,1 bo mat ti len tru)', hit['btn_up', 'body'])
c.no_hit('nut that xuyen nap', hit['btn', 'cap'])
c.no_hit('mu nut xuyen than', hit['bcap', 'body'])
c.no_hit('mu nut xuyen nap', hit['bcap', 'cap'])

json.dump({'touch-body.stl': S['colors'][P['color']], 'touch-cap.stl': S['colors']['cap'],
           'touch-button-cap.stl': S['colors'][P['color']]}, open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('TOUCH-BLOCK %s (%d loi) %dx%d num, cao %.1f, dinh nut z %.2f' % ('PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, H, plunger_top))
sys.exit(1 if nf else 0)
