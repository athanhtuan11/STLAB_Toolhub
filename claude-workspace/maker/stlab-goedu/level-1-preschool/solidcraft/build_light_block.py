"""Khoi den v0.3 (NHAP 2026-12-04) - STLab GoEdu cap 0 (mau giao). Dung brick_lib + brick-system.json (so chung)
+ light-block-params.json (so rieng). 6x6 num, cao 8 tam: than tim (vay kep num, san, vach, go, 2 vit day) + nap trang
36 num; mach RJ45 ban ngang 34 x 28 trong o dinh vi (han day vao bo TRUOC khi lap); LED KB003 trong cot vuong, tui sang O8.
Ra: stl-light/ (huong in), asm-light/ (vi tri lap + linh kien gia), light-block.sc. Skill: stlab-brick-block."""
import json, os, sys
from brick_lib import HERE, load_system, Grid, Model, block_body, block_cap, rj45_pocket, rj45_proxies, jack_gap, Checks

S = load_system()
P = json.load(open(os.path.join(HERE, 'light-block-params.json'), encoding='utf-8'))
STLD, ASMD, BUILD = (os.path.join(HERE, d) for d in ('stl-light', 'asm-light', 'build'))
for d in (STLD, ASMD, BUILD):
    os.makedirs(d, exist_ok=True)
g = Grid(S, P['nx'], P['ny'])
m = Model()
B = 'body'
ctx = block_body(m, B, g, S, P['plates'], screws=P['screws'], jack_gap=jack_gap(S))
rj45_pocket(m, B, ctx, S)

L = P['led']                                         # cot LED: rong, go do LED, cua so day cap phia truoc
lx, ly = L['pos']
post_top = ctx['BT'] - L['top_below_cap'] - 0.5
led_z0 = post_top - L['h']
po = L['w'] + 2 * L['clear'] + 2 * L['post_wall']
pk = L['w'] / 2 + L['clear']
m.box(B, "join", (lx - po / 2, lx + po / 2), (ly - po / 2, ly + po / 2), (ctx['FLT'] - 0.05, post_top))
m.box(B, "cut", (lx - pk, lx + pk), (ly - pk, ly + pk), (led_z0, post_top + 0.1))
m.box(B, "cut", (lx - pk + 1.0, lx + pk - 1.0), (ly - pk + 1.0, ly + pk - 1.0), (ctx['FLT'], led_z0 + 0.05))
m.box(B, "cut", (lx - 1.6, lx + 1.6), (ly - po / 2 - 0.1, ly), (ctx['FLT'], ctx['FLT'] + 4.0))

dp = P['diffuser_pocket']
block_cap(m, 'cap', g, S, ctx, 0.0, pockets=[(lx, ly, dp['d'], dp['depth'])])
m.copy('cap', 'cap_asm', dz=ctx['BT'])            # nap o vi tri lap = ban sao dich len (1 lenh, khong dung lai - 2026-12-18)

rj45_proxies(m, ctx, S)
m.box('x_led', "new", (lx - L['w'] / 2, lx + L['w'] / 2), (ly - L['w'] / 2, ly + L['w'] / 2), (led_z0, post_top))
sc = S['screw']
for i, (x, y) in enumerate(ctx['screws']):
    m.cyl('x_screw%d' % i, "new", 2.5, ctx['seat'], ctx['seat'] + sc['len'], x, y)

for n in ('body', 'cap'):
    m.export(n, os.path.join(STLD, 'light-' + n + '.stl'))
ASM = {'body': 'body', 'cap_asm': 'cap', 'x_jack': 'x-jack-rj45', 'x_board': 'x-board-rj45', 'x_led': 'x-led-kb003',
       'x_screw0': 'x-screw-m2-5x6-a', 'x_screw1': 'x-screw-m2-5x6-b'}
for n, f in ASM.items():
    m.export(n, os.path.join(ASMD, f + '.stl'))

c = Checks()
c.block_common(S, g, ctx)
sy = ctx['screws'][0][1]
c.ge('vanh bo -> tru vit (y)', (sy - sc['boss_od'] / 2) - ctx['board_y1'], 0.5)
c.ge('vanh bo -> cot LED (y)', (ly - po / 2) - ctx['board_y1'], 0.5)
c.ge('cot LED -> tru vit (x)', (abs(ctx['screws'][0][0]) - sc['boss_od'] / 2) - (abs(lx) + po / 2), 0.2)
c.ge('cot LED -> vach sau', ctx['iy'] - (ly + po / 2), 0.5)
c.ge('tui sang -> ranh nap', (ctx['iy'] - S['tongue']['clear']) - (ly + dp['d'] / 2), 0.4)

bodies = m.run(os.path.join(BUILD, 'light-block.json'), os.path.join(HERE, 'light-block.sc'), os.path.join(BUILD, 'light-result.json'))
json.dump({'light-body.stl': S['colors'][P['color']], 'light-cap.stl': S['colors']['cap']}, open(os.path.join(STLD, 'colors.json'), 'w'), indent=1)
nf = c.report(bodies)
print('LIGHT-BLOCK %s (%d loi) %dx%d num, cao %.1f' % ('PASS' if nf == 0 else 'FAIL', nf, g.nx, g.ny, ctx['H']))
sys.exit(1 if nf else 0)
